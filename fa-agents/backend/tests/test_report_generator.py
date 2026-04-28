"""Tests for report generator."""

import pytest

from report.generator import ReportGenerator


@pytest.fixture
def generator():
    return ReportGenerator()


def test_generate_with_structured_data(generator):
    state = {
        "stock_code": "000001.SZ",
        "stock_name": "平安银行",
        "fundamental_structured": {
            "overall_rating": "bullish",
            "confidence_score": 0.8,
            "revenue_analysis": "营收增长10%",
            "profit_quality": "盈利质量良好",
            "valuation_assessment": "估值合理",
            "risk_factors": [
                {"category": "financial", "description": "债务率偏高", "severity": "medium"}
            ],
        },
        "sentiment_structured": {
            "overall_sentiment_score": 2,
            "market_mood": "optimistic",
            "confidence_score": 0.75,
            "news_summary": [
                {"title": "利好新闻", "sentiment_score": 3, "key_event": True}
            ],
            "key_catalysts": ["政策利好"],
            "risk_signals": [],
        },
        "strategist_structured": {
            "bull_view": {
                "stance": "bull",
                "thesis": "看好",
                "key_arguments": ["理由1"],
                "confidence": "high",
            },
            "bear_view": {
                "stance": "bear",
                "thesis": "看空",
                "key_arguments": ["理由2"],
                "confidence": "medium",
            },
            "neutral_view": {
                "stance": "neutral",
                "thesis": "中性",
                "key_arguments": ["理由3"],
                "confidence": "medium",
            },
            "final_conclusion": "建议关注",
            "risk_level": "medium",
            "key_assumptions": ["假设1"],
            "confidence_score": 0.7,
        },
        "token_usage": 1000,
        "token_summary": {"total_tokens": 1000, "call_count": 5},
    }

    report = generator.generate(state)

    assert "平安银行" in report
    assert "000001.SZ" in report
    assert "看多" in report
    assert "营收增长10%" in report
    assert "乐观" in report
    assert "建议关注" in report
    assert "结构化数据：是" in report


def test_generate_with_text_fallback(generator):
    state = {
        "stock_code": "000002.SZ",
        "stock_name": "万科A",
        "fundamental_analysis": "基本面分析文本",
        "sentiment_analysis": "舆情分析文本",
        "bull_view": "看多观点",
        "bear_view": "看空观点",
        "neutral_view": "中性观点",
        "final_conclusion": "综合结论",
        "risk_level": "中",
        "token_usage": 500,
        "token_summary": {"total_tokens": 500, "call_count": 3},
    }

    report = generator.generate(state)

    assert "万科A" in report
    assert "基本面分析文本" in report
    assert "综合结论" in report
    assert "结构化数据：否" in report


def test_generate_header(generator):
    state = {
        "stock_code": "600519.SH",
        "stock_name": "贵州茅台",
        "token_usage": 0,
        "token_summary": {},
    }

    report = generator.generate(state)
    assert "贵州茅台 (600519.SH)" in report
