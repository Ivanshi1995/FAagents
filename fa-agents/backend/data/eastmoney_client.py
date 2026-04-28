"""East Money (东方财富) direct API client.

Provides supplementary data sources when Akshare/Tushare fail:
- Stock news (个股新闻)
- Company announcements (公司公告)
- Shareholder info (股东信息)
- Institutional holdings (机构持仓)
- Research reports (研报)
- Consensus expectations (一致预期)

Uses direct HTTP requests to East Money's public APIs.
"""

import json
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta

from core.logging import get_logger

logger = get_logger(__name__)

# East Money public API endpoints
EM_API_BASE = "https://datacenter-web.eastmoney.com/api/data/v1/get"
EM_SEARCH_API = "https://searchapi.eastmoney.com/api/suggest/get"

# Request headers to mimic browser
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://data.eastmoney.com/",
    "Accept": "application/json, text/plain, */*",
}


def _get(url: str, params: Optional[Dict] = None, timeout: int = 15) -> Optional[Dict]:
    """Make a GET request and return JSON response."""
    try:
        resp = requests.get(url, params=params, headers=DEFAULT_HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        logger.debug(f"East Money API request failed: {e}")
        return None


class EastMoneyClient:
    """Client for East Money public data APIs."""

    def get_stock_news(self, stock_code: str, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Fetch stock news from East Money search API.

        Args:
            stock_code: Stock code (e.g., '600519')
            limit: Number of news items to fetch

        Returns:
            List of news dicts with keys: title, url, datetime, source
        """
        pure_code = stock_code.split(".")[0]
        url = "https://searchapi.eastmoney.com/api/suggest/get"
        params = {
            "input": pure_code,
            "type": "14",
            "count": limit,
        }

        data = _get(url, params)
        if not data or "QuotationCodeTable" not in data:
            return None

        result = data["QuotationCodeTable"].get("Data", [])
        # This API returns stock suggestions, not news directly.
        # Fallback to news-specific endpoint.
        return self._get_news_via_list(pure_code, limit)

    def _get_news_via_list(self, stock_code: str, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Fetch news via East Money news list API."""
        url = "https://searchapi.eastmoney.com/api/suggest/get"
        params = {
            "input": stock_code,
            "type": "14",
            "count": limit,
        }
        data = _get(url, params)
        if not data:
            return None

        # Parse news from the response
        items = []
        raw_data = data.get("QuotationCodeTable", {}).get("Data", [])
        for item in raw_data:
            items.append({
                "title": item.get("Name", ""),
                "code": item.get("Code", ""),
                "market": item.get("Market", ""),
            })

        # If no direct news, try alternative endpoint
        if not items:
            return self._get_news_alternative(stock_code, limit)
        return items

    def _get_news_alternative(self, stock_code: str, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Alternative news API via East Money data center."""
        url = EM_API_BASE
        params = {
            "sortColumns": "NOTICE_DATE",
            "sortTypes": "-1",
            "pageSize": limit,
            "pageNumber": "1",
            "reportName": "RPT_CUSTOM_STOCK_REPORT",
            "columns": "ALL",
            "filter": f'(SECURITY_CODE="{stock_code}")',
        }
        data = _get(url, params)
        if not data or "result" not in data or "data" not in data["result"]:
            return None

        items = []
        for row in data["result"]["data"]:
            items.append({
                "title": row.get("TITLE", ""),
                "url": row.get("URL", ""),
                "datetime": row.get("NOTICE_DATE", ""),
                "source": "东方财富",
                "type": row.get("ANNOUNCEMENT_TYPE_NAME", "新闻"),
            })
        return items if items else None

    def get_announcements(self, stock_code: str, limit: int = 20) -> Optional[List[Dict[str, Any]]]:
        """Fetch company announcements (公司公告).

        Args:
            stock_code: Stock code (e.g., '600519')
            limit: Number of announcements

        Returns:
            List of announcement dicts
        """
        pure_code = stock_code.split(".")[0]
        url = EM_API_BASE
        params = {
            "sortColumns": "NOTICE_DATE",
            "sortTypes": "-1",
            "pageSize": limit,
            "pageNumber": "1",
            "reportName": "RPT_WEB_RESPREPORT",
            "columns": "SECURITY_CODE,SECURITY_NAME_ABBR,TITLE,PUBLISH_DATE,NOTICE_DATE,URL",
            "filter": f'(SECURITY_CODE="{pure_code}")',
        }

        data = _get(url, params)
        if not data or "result" not in data or "data" not in data.get("result", {}):
            return None

        items = []
        for row in data["result"]["data"]:
            items.append({
                "title": row.get("TITLE", ""),
                "stock_code": row.get("SECURITY_CODE", ""),
                "stock_name": row.get("SECURITY_NAME_ABBR", ""),
                "publish_date": row.get("PUBLISH_DATE", ""),
                "notice_date": row.get("NOTICE_DATE", ""),
                "url": row.get("URL", ""),
            })
        return items if items else None

    def get_shareholders(self, stock_code: str, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Fetch top shareholders (十大流通股东).

        Args:
            stock_code: Stock code
            limit: Number of shareholder records

        Returns:
            List of shareholder dicts
        """
        pure_code = stock_code.split(".")[0]
        url = EM_API_BASE
        params = {
            "sortColumns": "REPORT_DATE",
            "sortTypes": "-1",
            "pageSize": limit,
            "pageNumber": "1",
            "reportName": "RPT_DMSK_HOLDERS",
            "columns": "ALL",
            "filter": f'(SECURITY_CODE="{pure_code}")',
        }

        data = _get(url, params)
        if not data or "result" not in data or "data" not in data.get("result", {}):
            return None

        items = []
        for row in data["result"]["data"]:
            items.append({
                "holder_name": row.get("HOLDER_NAME", ""),
                "holder_type": row.get("HOLDER_TYPE", ""),
                "hold_ratio": row.get("HOLD_RATIO", None),
                "hold_num": row.get("HOLD_NUM", None),
                "chg_ratio": row.get("CHG_RATIO", None),
                "report_date": row.get("REPORT_DATE", ""),
            })
        return items if items else None

    def get_research_reports(self, stock_code: str, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Fetch analyst research reports (研报).

        Args:
            stock_code: Stock code
            limit: Number of reports

        Returns:
            List of research report dicts with analyst, rating, target price
        """
        pure_code = stock_code.split(".")[0]
        url = EM_API_BASE
        params = {
            "sortColumns": "REPORT_DATE",
            "sortTypes": "-1",
            "pageSize": limit,
            "pageNumber": "1",
            "reportName": "RPT_RESEARCH_REPORT",
            "columns": "ALL",
            "filter": f'(SECURITY_CODE="{pure_code}")',
        }

        data = _get(url, params)
        if not data or "result" not in data or "data" not in data.get("result", {}):
            return None

        items = []
        for row in data["result"]["data"]:
            items.append({
                "title": row.get("TITLE", ""),
                "organ": row.get("ORG_NAME", ""),
                "author": row.get("AUTHOR_NAME", ""),
                "rating": row.get("RATING_NAME", ""),
                "target_price": row.get("TARGET_PRICE", None),
                "report_date": row.get("REPORT_DATE", ""),
                "industry": row.get("INDUSTRY_NAME", ""),
            })
        return items if items else None

    def get_consensus_expectation(self, stock_code: str) -> Optional[Dict[str, Any]]:
        """Fetch consensus earnings expectations (一致预期).

        Returns:
            Dict with consensus EPS, revenue, net profit forecasts
        """
        pure_code = stock_code.split(".")[0]
        url = EM_API_BASE
        params = {
            "sortColumns": "REPORT_DATE",
            "sortTypes": "-1",
            "pageSize": "10",
            "pageNumber": "1",
            "reportName": "RPT_STOCK_YJYG",
            "columns": "ALL",
            "filter": f'(SECURITY_CODE="{pure_code}")',
        }

        data = _get(url, params)
        if not data or "result" not in data or "data" not in data.get("result", {}):
            return None

        rows = data["result"]["data"]
        if not rows:
            return None

        # Aggregate consensus data
        latest = rows[0]
        return {
            "stock_code": pure_code,
            "report_date": latest.get("REPORT_DATE", ""),
            "eps_forecast": latest.get("EPS_FORECAST", None),
            "revenue_forecast": latest.get("REVENUE_FORECAST", None),
            "profit_forecast": latest.get("PROFIT_FORECAST", None),
            "pe_forecast": latest.get("PE_FORECAST", None),
            "institution_count": latest.get("INSTITUTION_COUNT", None),
            "rating_count": latest.get("RATING_COUNT", None),
            "buy_ratio": latest.get("BUY_RATIO", None),
            "hold_ratio": latest.get("HOLD_RATIO", None),
            "sell_ratio": latest.get("SELL_RATIO", None),
        }

    def get_institutional_holdings(self, stock_code: str, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """Fetch institutional fund holdings (基金持仓).

        Args:
            stock_code: Stock code
            limit: Number of fund records

        Returns:
            List of fund holding dicts
        """
        pure_code = stock_code.split(".")[0]
        url = EM_API_BASE
        params = {
            "sortColumns": "REPORT_DATE",
            "sortTypes": "-1",
            "pageSize": limit,
            "pageNumber": "1",
            "reportName": "RPT_STOCK_HOLDER_FUND",
            "columns": "ALL",
            "filter": f'(SECURITY_CODE="{pure_code}")',
        }

        data = _get(url, params)
        if not data or "result" not in data or "data" not in data.get("result", {}):
            return None

        items = []
        for row in data["result"]["data"]:
            items.append({
                "fund_name": row.get("FUND_NAME", ""),
                "fund_code": row.get("FUND_CODE", ""),
                "hold_num": row.get("HOLD_NUM", None),
                "hold_ratio": row.get("HOLD_RATIO", None),
                "chg_num": row.get("CHG_NUM", None),
                "report_date": row.get("REPORT_DATE", ""),
            })
        return items if items else None


eastmoney_client = EastMoneyClient()
