import tushare as ts
import pandas as pd
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from core.config import settings
from core.exceptions import DataSourceException


class TushareClient:
    """Tushare数据客户端封装（纯数据获取，无缓存逻辑）"""

    def __init__(self):
        self.pro = None
        if settings.tushare_token:
            try:
                self.pro = ts.pro_api(settings.tushare_token.get_secret_value())
            except Exception:
                pass

    def _safe_call(self, func, **kwargs):
        """安全调用，异常时返回None"""
        if self.pro is None:
            return None
        try:
            df = func(**kwargs)
            if df is None or df.empty:
                return None
            return df
        except Exception as e:
            raise DataSourceException(f"Tushare API error: {e}")

    def get_stock_basic(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取股票基本信息"""
        if self.pro is None:
            return None

        ts_code = stock_code
        if "." not in stock_code:
            if stock_code.startswith("6"):
                ts_code = f"{stock_code}.SH"
            else:
                ts_code = f"{stock_code}.SZ"

        df = self._safe_call(self.pro.stock_basic, ts_code=ts_code)
        if df is None:
            return None

        return {
            "ts_code": df.iloc[0]["ts_code"],
            "name": df.iloc[0]["name"],
            "industry": df.iloc[0].get("industry", ""),
            "market": df.iloc[0].get("market", ""),
        }

    def get_daily_price(self, stock_code: str, days: int = 60) -> Optional[pd.DataFrame]:
        """获取日线行情"""
        if self.pro is None:
            return None

        end_date = datetime.now().strftime("%Y%m%d")
        start_date = (datetime.now() - timedelta(days=days + 30)).strftime("%Y%m%d")

        df = self._safe_call(
            self.pro.daily,
            ts_code=stock_code,
            start_date=start_date,
            end_date=end_date,
        )
        if df is None:
            return None

        return df.sort_values("trade_date").tail(days)

    def get_financial_data(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """获取财务数据（三大表核心指标）"""
        if self.pro is None:
            return None

        end_date = datetime.now().strftime("%Y%m%d")

        income_df = self._safe_call(
            self.pro.income, ts_code=stock_code, end_date=end_date, limit=1
        )
        balance_df = self._safe_call(
            self.pro.balancesheet, ts_code=stock_code, end_date=end_date, limit=1
        )
        cashflow_df = self._safe_call(
            self.pro.cashflow, ts_code=stock_code, end_date=end_date, limit=1
        )
        fina_df = self._safe_call(
            self.pro.fina_indicator, ts_code=stock_code, end_date=end_date, limit=1
        )

        result = {}
        if income_df is not None:
            row = income_df.iloc[0]
            result["revenue"] = row.get("total_revenue", 0) / 1e8
            result["net_profit"] = row.get("n_income", 0) / 1e8
            result["gross_profit"] = row.get("total_cogs", 0) / 1e8

        if balance_df is not None:
            row = balance_df.iloc[0]
            result["total_assets"] = row.get("total_assets", 0) / 1e8
            result["total_liabilities"] = row.get("total_liab", 0) / 1e8
            result["equity"] = row.get("total_hldr_eqy_exc_min_int", 0) / 1e8

        if cashflow_df is not None:
            row = cashflow_df.iloc[0]
            result["operate_cashflow"] = row.get("n_cashflow_act", 0) / 1e8

        if fina_df is not None:
            row = fina_df.iloc[0]
            result["roe"] = row.get("roe", 0)
            result["gross_margin"] = row.get("grossprofit_margin", 0)
            result["net_margin"] = row.get("netprofit_margin", 0)
            result["debt_ratio"] = row.get("debt_to_assets", 0)
            result["eps"] = row.get("eps", 0)

        if result:
            return result
        return None

    def get_company_news(self, stock_code: str, limit: int = 10) -> Optional[list]:
        """获取公司新闻"""
        if self.pro is None:
            return None

        df = self._safe_call(self.pro.major_news, ts_code=stock_code, limit=limit)
        if df is None:
            return None

        news = []
        for _, row in df.iterrows():
            news.append({
                "title": row.get("title", ""),
                "content": row.get("content", "")[:500],
                "datetime": row.get("datetime", ""),
                "source": row.get("src", ""),
            })
        return news


tushare_client = TushareClient()
