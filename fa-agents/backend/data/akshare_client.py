import akshare as ak
import pandas as pd
from typing import Optional, Dict, Any, List
from datetime import datetime

from core.exceptions import DataSourceException


class AkshareClient:
    """Akshare数据客户端封装（纯数据获取，无缓存逻辑）"""

    def _safe_call(self, func, *args, **kwargs):
        """安全调用"""
        try:
            return func(*args, **kwargs)
        except Exception as e:
            raise DataSourceException(f"Akshare API error: {e}")

    def get_stock_info(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取股票信息"""
        pure_code = stock_code.split(".")[0]
        try:
            df = ak.stock_individual_info_em(symbol=pure_code)
            if df is None or df.empty:
                return None
            result = {}
            for _, row in df.iterrows():
                result[row["item"]] = row["value"]
            return result
        except Exception:
            return None

    def get_daily_price(self, stock_code: str, period: str = "60") -> Optional[pd.DataFrame]:
        """获取日线行情"""
        pure_code = stock_code.split(".")[0]
        try:
            df = ak.stock_zh_a_hist(
                symbol=pure_code,
                period="daily",
                start_date="20240101",
                adjust="qfq",
            )
            if df is None or df.empty:
                return None
            return df.tail(int(period))
        except Exception:
            return None

    def get_news(self, stock_code: str, limit: int = 10) -> Optional[List[Dict]]:
        """获取个股新闻"""
        pure_code = stock_code.split(".")[0]
        try:
            df = ak.stock_news_em(symbol=pure_code)
            if df is None or df.empty:
                return None
            df = df.head(limit)
            news = []
            for _, row in df.iterrows():
                news.append({
                    "title": row.get("新闻标题", ""),
                    "content": row.get("新闻内容", "")[:500],
                    "datetime": row.get("发布时间", ""),
                    "source": row.get("文章来源", ""),
                })
            return news
        except Exception:
            return None

    def get_financial_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取财务数据（财务摘要核心指标）"""
        pure_code = stock_code.split(".")[0]
        try:
            df = ak.stock_financial_abstract(symbol=pure_code)
            if df is None or df.empty:
                return None

            result = {}
            latest_col = None
            for col in df.columns:
                if col not in ["选项", "指标"] and str(col).isdigit():
                    latest_col = col
                    break

            if not latest_col:
                for col in df.columns[2:]:
                    latest_col = col
                    break

            for _, row in df.iterrows():
                indicator = row.get("指标", "")
                value = row.get(latest_col, 0)
                if indicator == "归母净利润":
                    result["net_profit"] = round(float(value) / 1e8, 2)
                elif indicator == "营业总收入":
                    result["revenue"] = round(float(value) / 1e8, 2)
                elif indicator == "毛利率":
                    result["gross_margin"] = round(float(value), 2)
                elif indicator == "净资产收益率":
                    result["roe"] = round(float(value), 2)
                elif indicator == "基本每股收益":
                    result["eps"] = round(float(value), 2)

            if result:
                return result
            return None
        except Exception:
            return None

    def get_market_sentiment(self) -> Optional[Dict[str, Any]]:
        """获取市场情绪指标"""
        try:
            df = ak.stock_zt_pool_em(date=datetime.now().strftime("%Y%m%d"))
            zt_count = len(df) if df is not None else 0

            df_dt = ak.stock_zt_pool_dtgc_em(date=datetime.now().strftime("%Y%m%d"))
            dt_count = len(df_dt) if df_dt is not None else 0

            return {
                "zt_count": zt_count,
                "dt_count": dt_count,
                "date": datetime.now().strftime("%Y-%m-%d"),
            }
        except Exception:
            return None


akshare_client = AkshareClient()
