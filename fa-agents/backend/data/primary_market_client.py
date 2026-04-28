"""Primary market data client for IPO and SEO (定增) data."""

import akshare as ak
import pandas as pd
from typing import Optional, Dict, Any, List
from datetime import datetime

from core.exceptions import DataSourceException
from core.logging import get_logger

logger = get_logger(__name__)


class PrimaryMarketClient:
    """一级市场数据客户端（IPO申报、IPO审核、定增预案）"""

    def _safe_call(self, func, *args, **kwargs):
        """安全调用，异常时返回None"""
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.warning(f"Primary market data fetch failed: {e}")
            return None

    def get_ipo_pipeline(self) -> Optional[List[Dict[str, Any]]]:
        """获取IPO申报企业列表（审核状态维度）.

        Returns:
            企业列表，每个企业包含：企业名称、股票简称、股票代码、上市板块、
            上会日期、审核状态、主承销商、发行数量、拟融资额等
        """
        df = self._safe_call(ak.stock_ipo_review_em)
        if df is None or df.empty:
            return None

        records = []
        for _, row in df.iterrows():
            records.append({
                "company_name": row.get("企业名称", ""),
                "stock_short_name": row.get("股票简称", ""),
                "stock_code": row.get("股票代码", ""),
                "exchange": row.get("上市板块", ""),
                "review_date": self._parse_date(row.get("上会日期")),
                "status": row.get("审核状态", ""),
                "underwriter": row.get("主承销商", ""),
                "issue_shares": self._parse_int(row.get("发行数量(股)")),
                "planned_fundraising": self._parse_float(row.get("拟融资额(元)")),
                "announcement_date": self._parse_date(row.get("公告日期")),
                "listing_date": self._parse_date(row.get("上市日期")),
            })
        return records

    def get_ipo_declarations(self) -> Optional[List[Dict[str, Any]]]:
        """获取IPO申报企业列表（申报维度）.

        Returns:
            企业列表，每个企业包含：企业名称、最新状态、注册地、保荐机构、
            律师事务所、会计师事务所、拟上市地点、更新日期、招股说明书URL
        """
        df = self._safe_call(ak.stock_ipo_declare_em)
        if df is None or df.empty:
            return None

        records = []
        for _, row in df.iterrows():
            records.append({
                "company_name": row.get("企业名称", ""),
                "status": row.get("最新状态", ""),
                "registration_location": row.get("注册地", ""),
                "sponsor": row.get("保荐机构", ""),
                "law_firm": row.get("律师事务所", ""),
                "accounting_firm": row.get("会计师事务所", ""),
                "target_exchange": row.get("拟上市地点", ""),
                "update_date": self._parse_date(row.get("更新日期")),
                "prospectus_url": row.get("招股说明书", ""),
            })
        return records

    def get_ipo_detail(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取单个IPO企业的详细信息.

        通过 stock_ipo_review_em 筛选匹配的股票代码返回详情。
        """
        pipeline = self.get_ipo_pipeline()
        if not pipeline:
            return None

        for item in pipeline:
            if item.get("stock_code") == stock_code:
                return item

        # 尝试通过企业名称模糊匹配（股票代码可能为空或不同格式）
        return None

    def get_seo_pipeline(self) -> Optional[List[Dict[str, Any]]]:
        """获取定增（非公开发行）预案列表.

        Note: Akshare 没有直接的定增接口，当前返回 None。
        后续可通过 Tushare 的 `refinancing` 接口或 Akshare 新增接口补充。
        """
        logger.debug("SEO pipeline not available via Akshare; returning None")
        return None

    def get_seo_detail(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取单个定增方案的详细信息.

        Note: Akshare 没有直接的定增接口，当前返回 None。
        """
        logger.debug("SEO detail not available via Akshare; returning None")
        return None

    @staticmethod
    def _parse_date(value) -> Optional[str]:
        """解析日期字段为 ISO 格式字符串."""
        if value is None or pd.isna(value):
            return None
        if isinstance(value, datetime):
            return value.date().isoformat()
        if isinstance(value, pd.Timestamp):
            return value.date().isoformat()
        if isinstance(value, str):
            return value
        return str(value)

    @staticmethod
    def _parse_int(value) -> Optional[int]:
        """解析整数字段."""
        if value is None or pd.isna(value):
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _parse_float(value) -> Optional[float]:
        """解析浮点字段."""
        if value is None or pd.isna(value):
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None


primary_market_client = PrimaryMarketClient()
