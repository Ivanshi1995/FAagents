from typing import Optional, Dict, Any, List, Callable
import pandas as pd

from core.config import settings
from core.logging import get_logger
from core.exceptions import DataSourceException
from data.akshare_client import akshare_client
from data.tushare_client import tushare_client
from data.primary_market_client import primary_market_client
from data.valuation_linkage_client import valuation_linkage_client
from data.eastmoney_client import eastmoney_client
from data.cache import cache
from data.retry import data_retry
from data.circuit_breaker import CircuitBreaker
from data.quality import DataQualityScorer

logger = get_logger(__name__)


class DataManager:
    """数据管理器：统一数据获取、缓存、来源追踪、弹性降级和质量评分.

    Resilience features:
    - Retry: 每个数据源调用自动重试 (tenacity)
    - Circuit breaker: 连续失败时快速失败，保护下游
    - Fallback: Akshare 失败时自动降级到 Tushare
    - Quality scoring: 对返回数据进行质量评分
    """

    def __init__(self):
        self.primary = akshare_client
        self.fallback = tushare_client
        self.primary_market = primary_market_client
        self.valuation_linkage = valuation_linkage_client
        self.eastmoney = eastmoney_client
        self.scorer = DataQualityScorer()
        self.cb_akshare = CircuitBreaker(
            name="akshare",
            failure_threshold=settings.circuit_breaker_failure_threshold,
            recovery_timeout=settings.circuit_breaker_recovery_timeout,
        )
        self.cb_tushare = CircuitBreaker(
            name="tushare",
            failure_threshold=max(2, settings.circuit_breaker_failure_threshold // 2),
            recovery_timeout=settings.circuit_breaker_recovery_timeout * 2,
        )

    def _cache_key(self, method: str, stock_code: str) -> str:
        return f"dm:{method}:{stock_code}"

    @data_retry
    def _call_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """带重试的通用调用包装器."""
        return func(*args, **kwargs)

    def _fetch_with_resilience(
        self,
        stock_code: str,
        method: str,
        ttl: int,
        primary_func: Callable,
        fallback_func: Optional[Callable] = None,
        quality_scorer: Optional[Callable] = None,
        cache_key_override: Optional[str] = None,
    ) -> Any:
        """统一弹性获取流程：缓存 → 主源(重试+熔断) → 备用源 → 质量评分 → 缓存.

        Args:
            stock_code: 股票代码
            method: 方法标识（用于缓存键和日志）
            ttl: 缓存 TTL（秒）
            primary_func: 主数据源调用函数（无参 lambda）
            fallback_func: 备用数据源调用函数（无参 lambda），可选
            quality_scorer: 质量评分函数，可选
            cache_key_override: 自定义缓存键，可选

        Returns:
            获取到的数据，所有尝试均失败时返回 None
        """
        cache_key = cache_key_override or self._cache_key(method, stock_code)
        cached_data, meta = cache.get_with_meta(cache_key)

        if cached_data is not None:
            logger.debug(
                f"Cache hit: {cache_key}, source={meta.get('source') if meta else 'unknown'}"
            )
            return cached_data

        logger.debug(f"Cache miss: {cache_key}, fetching with resilience")
        result = None
        source = None
        quality_result = None

        # 1. Try primary source with circuit breaker + retry
        try:
            result = self.cb_akshare.call(self._call_with_retry, primary_func)
            source = "akshare"
            logger.debug(f"Primary source succeeded: {method}({stock_code})")
        except Exception as e_primary:
            logger.warning(
                f"Primary source failed for {method}({stock_code}): {e_primary}"
            )

            # 2. Try fallback source if available
            if fallback_func is not None:
                try:
                    result = self.cb_tushare.call(self._call_with_retry, fallback_func)
                    source = "tushare"
                    logger.info(
                        f"Fallback succeeded for {method}({stock_code})"
                    )
                except Exception as e_fallback:
                    logger.error(
                        f"Fallback also failed for {method}({stock_code}): {e_fallback}"
                    )

        if result is not None and quality_scorer is not None:
            try:
                quality_result = quality_scorer(result)
                if quality_result and quality_result.get("score", 1.0) < 0.5:
                    logger.warning(
                        f"Low data quality for {method}({stock_code}): "
                        f"score={quality_result['score']}, issues={quality_result['issues']}"
                    )
            except Exception as e:
                logger.error(f"Quality scoring failed: {e}")

        if result is not None:
            extra_meta = {}
            if quality_result:
                extra_meta["quality"] = quality_result
            # Convert DataFrame to list of dicts for JSON serialization
            cache_data = result
            if isinstance(result, pd.DataFrame):
                cache_data = result.to_dict("records")
            cache.set_with_meta(
                key=cache_key,
                data=cache_data,
                source=source or "unknown",
                expire=ttl,
                extra_meta=extra_meta,
            )

        return result

    def get_stock_basic(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取股票基本信息."""
        return self._fetch_with_resilience(
            stock_code=stock_code,
            method="stock_basic",
            ttl=86400 * 7,
            primary_func=lambda: self.primary.get_stock_info(stock_code),
            fallback_func=lambda: self.fallback.get_stock_basic(stock_code),
        )

    def get_daily_price(self, stock_code: str, days: int = 60) -> Optional[pd.DataFrame]:
        """获取日线行情."""
        result = self._fetch_with_resilience(
            stock_code=stock_code,
            method="daily_price",
            ttl=settings.cache_ttl_price,
            primary_func=lambda: self.primary.get_daily_price(stock_code, str(days)),
            fallback_func=lambda: self.fallback.get_daily_price(stock_code, days),
            quality_scorer=lambda r: self.scorer.score_price(r if isinstance(r, pd.DataFrame) else pd.DataFrame(r) if isinstance(r, list) else None),
        )
        if isinstance(result, list):
            return pd.DataFrame(result)
        return result

    def get_financial_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取财务数据."""
        return self._fetch_with_resilience(
            stock_code=stock_code,
            method="financial",
            ttl=settings.cache_ttl_financial,
            primary_func=lambda: self.primary.get_financial_data(stock_code),
            fallback_func=lambda: self.fallback.get_financial_data(stock_code),
            quality_scorer=self.scorer.score_financial,
        )

    def get_news(self, stock_code: str, limit: int = 10) -> Optional[List[Dict]]:
        """获取新闻."""
        cache_key = f"dm:news:{stock_code}:{limit}"
        return self._fetch_with_resilience(
            stock_code=stock_code,
            method="news",
            ttl=settings.cache_ttl_news,
            primary_func=lambda: self.primary.get_news(stock_code, limit),
            fallback_func=lambda: self.fallback.get_company_news(stock_code, limit),
            quality_scorer=self.scorer.score_news,
            cache_key_override=cache_key,
        )

    def get_market_sentiment(self) -> Optional[Dict[str, Any]]:
        """获取市场情绪（全市场，无 stock_code 维度）."""
        cache_key = "dm:market_sentiment:daily"
        cached_data, meta = cache.get_with_meta(cache_key)

        if cached_data is not None:
            logger.debug("Cache hit: market_sentiment")
            return cached_data

        # 市场情绪不尝试 fallback（Tushare 没有等价接口）
        try:
            result = self.cb_akshare.call(self._call_with_retry, lambda: self.primary.get_market_sentiment())
            if result is not None:
                cache.set_with_meta(
                    key=cache_key,
                    data=result,
                    source="akshare",
                    expire=settings.cache_ttl_sentiment,
                )
            return result
        except Exception as e:
            logger.error(f"Market sentiment fetch failed: {e}")
            return None

    def get_ipo_pipeline(self) -> Optional[List[Dict[str, Any]]]:
        """获取IPO申报企业列表（审核状态维度）."""
        cache_key = "dm:ipo:pipeline"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached

        try:
            result = self.primary_market.get_ipo_pipeline()
            if result is not None:
                cache.set_with_meta(
                    key=cache_key,
                    data=result,
                    source="akshare",
                    expire=settings.cache_ttl_price,
                )
            return result
        except Exception as e:
            logger.error(f"IPO pipeline fetch failed: {e}")
            return None

    def get_ipo_detail(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取单个IPO企业详情."""
        return self.primary_market.get_ipo_detail(stock_code)

    def get_seo_pipeline(self) -> Optional[List[Dict[str, Any]]]:
        """获取定增预案列表."""
        cache_key = "dm:seo:pipeline"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached

        try:
            result = self.primary_market.get_seo_pipeline()
            if result is not None:
                cache.set_with_meta(
                    key=cache_key,
                    data=result,
                    source="akshare",
                    expire=settings.cache_ttl_price,
                )
            return result
        except Exception as e:
            logger.error(f"SEO pipeline fetch failed: {e}")
            return None

    def get_seo_detail(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取单个定增方案详情."""
        return self.primary_market.get_seo_detail(stock_code)

    def get_data_freshness(
        self, stock_code: str, data_type: str
    ) -> Optional[Dict[str, Any]]:
        """查询指定数据的新鲜度元数据.

        Returns:
            元数据字典，包含 cached_at / source / ttl / quality；
            缓存不存在时返回 None
        """
        if data_type == "news":
            cache_key = f"dm:news:{stock_code}:10"
        elif data_type == "market_sentiment":
            cache_key = "dm:market_sentiment:daily"
        else:
            cache_key = self._cache_key(data_type, stock_code)

        _, meta = cache.get_with_meta(cache_key)
        return meta

    def get_valuation_linkage(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取估值联动数据（同行业可比公司估值对标）."""
        cache_key = f"dm:valuation_linkage:{stock_code}"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached

        try:
            result = self.valuation_linkage.get_linkage_data(stock_code)
            if result and result.get("peers"):
                cache.set_with_meta(
                    key=cache_key,
                    data=result,
                    source="valuation_linkage",
                    expire=settings.cache_ttl_price,
                )
            return result
        except Exception as e:
            logger.error(f"Valuation linkage fetch failed: {e}")
            return None

    def get_announcements(self, stock_code: str, limit: int = 20) -> Optional[List[Dict]]:
        """获取公司公告（东方财富）."""
        cache_key = f"dm:announcements:{stock_code}:{limit}"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached
        try:
            result = self.eastmoney.get_announcements(stock_code, limit)
            if result:
                cache.set_with_meta(key=cache_key, data=result, source="eastmoney", expire=settings.cache_ttl_news)
            return result
        except Exception as e:
            logger.error(f"Announcements fetch failed: {e}")
            return None

    def get_shareholders(self, stock_code: str, limit: int = 10) -> Optional[List[Dict]]:
        """获取十大流通股东（东方财富）."""
        cache_key = f"dm:shareholders:{stock_code}:{limit}"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached
        try:
            result = self.eastmoney.get_shareholders(stock_code, limit)
            if result:
                cache.set_with_meta(key=cache_key, data=result, source="eastmoney", expire=settings.cache_ttl_financial)
            return result
        except Exception as e:
            logger.error(f"Shareholders fetch failed: {e}")
            return None

    def get_research_reports(self, stock_code: str, limit: int = 10) -> Optional[List[Dict]]:
        """获取机构研报（东方财富）."""
        cache_key = f"dm:research_reports:{stock_code}:{limit}"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached
        try:
            result = self.eastmoney.get_research_reports(stock_code, limit)
            if result:
                cache.set_with_meta(key=cache_key, data=result, source="eastmoney", expire=settings.cache_ttl_news)
            return result
        except Exception as e:
            logger.error(f"Research reports fetch failed: {e}")
            return None

    def get_consensus_expectation(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取一致预期盈利预测（东方财富）."""
        cache_key = f"dm:consensus:{stock_code}"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached
        try:
            result = self.eastmoney.get_consensus_expectation(stock_code)
            if result:
                cache.set_with_meta(key=cache_key, data=result, source="eastmoney", expire=settings.cache_ttl_financial)
            return result
        except Exception as e:
            logger.error(f"Consensus expectation fetch failed: {e}")
            return None

    def get_institutional_holdings(self, stock_code: str, limit: int = 10) -> Optional[List[Dict]]:
        """获取机构持仓（东方财富）."""
        cache_key = f"dm:inst_holdings:{stock_code}:{limit}"
        cached, meta = cache.get_with_meta(cache_key)
        if cached is not None:
            return cached
        try:
            result = self.eastmoney.get_institutional_holdings(stock_code, limit)
            if result:
                cache.set_with_meta(key=cache_key, data=result, source="eastmoney", expire=settings.cache_ttl_financial)
            return result
        except Exception as e:
            logger.error(f"Institutional holdings fetch failed: {e}")
            return None

    def invalidate(self, stock_code: str, data_type: Optional[str] = None):
        """使指定股票的数据缓存失效."""
        if data_type:
            if data_type == "market_sentiment":
                cache.delete("dm:market_sentiment:daily")
            else:
                cache.delete(self._cache_key(data_type, stock_code))
            logger.info(f"Cache invalidated: {data_type} for {stock_code}")
        else:
            for method in ["stock_basic", "daily_price", "financial", "news"]:
                cache.delete(self._cache_key(method, stock_code))
            logger.info(f"All cache invalidated for {stock_code}")


data_manager = DataManager()
