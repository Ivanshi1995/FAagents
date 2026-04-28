"""Data quality scoring for fetched financial data."""

from typing import Dict, Any, List, Optional

import pandas as pd

from core.logging import get_logger

logger = get_logger(__name__)


class DataQualityScorer:
    """Score data quality on completeness and validity."""

    def score_financial(self, data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Score financial data quality.

        Checks:
        - Key fields present: revenue, net_profit, roe, eps, gross_margin
        - Revenue > 0
        - ROE between -50 and 100
        - EPS is not None
        """
        if data is None:
            return {"score": 0.0, "completeness": 0.0, "validity": 0.0, "issues": ["no data"]}

        issues: List[str] = []
        expected_fields = ["revenue", "net_profit", "roe", "eps", "gross_margin"]
        present_fields = [f for f in expected_fields if f in data and data[f] is not None]
        completeness = len(present_fields) / len(expected_fields)

        # Validity checks
        validity_checks = 0
        total_validity = 3

        revenue = data.get("revenue")
        if revenue is not None:
            if revenue <= 0:
                issues.append(f"invalid revenue: {revenue}")
            else:
                validity_checks += 1
        else:
            issues.append("missing revenue")

        roe = data.get("roe")
        if roe is not None:
            if roe < -50 or roe > 100:
                issues.append(f"roe out of range: {roe}")
            else:
                validity_checks += 1
        else:
            issues.append("missing roe")

        eps = data.get("eps")
        if eps is not None:
            validity_checks += 1
        else:
            issues.append("missing eps")

        validity = validity_checks / total_validity if total_validity > 0 else 0.0
        score = (completeness * 0.5) + (validity * 0.5)

        return {
            "score": round(score, 2),
            "completeness": round(completeness, 2),
            "validity": round(validity, 2),
            "issues": issues,
        }

    def score_price(self, df: Optional[pd.DataFrame]) -> Dict[str, Any]:
        """Score price data quality.

        Checks:
        - DataFrame is not empty
        - No negative close prices
        - Data spans expected rows
        """
        if df is None or df.empty:
            return {"score": 0.0, "completeness": 0.0, "validity": 0.0, "issues": ["no data"]}

        issues: List[str] = []

        completeness = 1.0
        validity_checks = 0
        total_validity = 2

        # Check for negative prices
        if "close" in df.columns:
            if (df["close"] < 0).any():
                issues.append("negative close prices found")
            else:
                validity_checks += 1
        elif "收盘" in df.columns:
            if (df["收盘"] < 0).any():
                issues.append("negative close prices found")
            else:
                validity_checks += 1
        else:
            issues.append("no close price column")

        # Check for reasonable row count (at least 1)
        if len(df) > 0:
            validity_checks += 1
        else:
            issues.append("empty price dataframe")

        validity = validity_checks / total_validity if total_validity > 0 else 0.0
        score = (completeness * 0.5) + (validity * 0.5)

        return {
            "score": round(score, 2),
            "completeness": round(completeness, 2),
            "validity": round(validity, 2),
            "issues": issues,
        }

    def score_news(self, news: Optional[List[Dict]]) -> Dict[str, Any]:
        """Score news data quality.

        Checks:
        - At least 1 item
        - Each item has title and datetime
        """
        if news is None:
            return {"score": 0.0, "completeness": 0.0, "validity": 0.0, "issues": ["no data"]}

        issues: List[str] = []

        if len(news) == 0:
            issues.append("empty news list")
            return {"score": 0.0, "completeness": 0.0, "validity": 0.0, "issues": issues}

        completeness = 1.0
        valid_items = 0
        for item in news:
            if item.get("title") and item.get("datetime"):
                valid_items += 1
            else:
                issues.append(f"incomplete news item: {item}")

        validity = valid_items / len(news) if news else 0.0
        score = (completeness * 0.5) + (validity * 0.5)

        return {
            "score": round(score, 2),
            "completeness": round(completeness, 2),
            "validity": round(validity, 2),
            "issues": issues,
        }
