"""Tests for data quality scorer and circuit breaker."""

import pytest

from data.quality import DataQualityScorer
from data.circuit_breaker import CircuitBreaker, CircuitBreakerOpen


class TestDataQualityScorer:
    @pytest.fixture
    def scorer(self):
        return DataQualityScorer()

    def test_score_financial_complete(self, scorer):
        data = {
            "revenue": 100.0,
            "net_profit": 50.0,
            "roe": 15.0,
            "eps": 2.5,
            "gross_margin": 30.0,
        }
        result = scorer.score_financial(data)
        assert result["score"] > 0.8
        assert result["completeness"] == 1.0
        assert result["validity"] == 1.0
        assert len(result["issues"]) == 0

    def test_score_financial_invalid(self, scorer):
        data = {"revenue": -10.0, "roe": 200.0}
        result = scorer.score_financial(data)
        assert result["score"] < 0.5
        assert len(result["issues"]) > 0

    def test_score_financial_none(self, scorer):
        result = scorer.score_financial(None)
        assert result["score"] == 0.0
        assert result["issues"] == ["no data"]

    def test_score_price_none(self, scorer):
        result = scorer.score_price(None)
        assert result["score"] == 0.0

    def test_score_news_complete(self, scorer):
        news = [{"title": "News", "datetime": "2024-01-01"}]
        result = scorer.score_news(news)
        assert result["score"] == 1.0
        assert len(result["issues"]) == 0

    def test_score_news_empty(self, scorer):
        result = scorer.score_news([])
        assert result["score"] == 0.0

    def test_score_news_incomplete(self, scorer):
        news = [{"title": "", "datetime": ""}]
        result = scorer.score_news(news)
        assert result["score"] < 1.0
        assert len(result["issues"]) > 0


class TestCircuitBreaker:
    def test_initial_state(self):
        cb = CircuitBreaker("test", 3, 30, 60)
        assert cb.state == "closed"

    def test_opens_after_threshold(self):
        cb = CircuitBreaker("test", 2, 1, 10)

        def fail():
            raise Exception("fail")

        for _ in range(2):
            try:
                cb.call(fail)
            except Exception:
                pass

        assert cb.state == "open"

    def test_fast_fail_when_open(self):
        cb = CircuitBreaker("test", 1, 30, 60)

        def fail():
            raise Exception("fail")

        try:
            cb.call(fail)
        except Exception:
            pass

        with pytest.raises(CircuitBreakerOpen):
            cb.call(lambda: "ok")

    def test_closes_on_success(self):
        cb = CircuitBreaker("test", 5, 30, 60)
        result = cb.call(lambda: "success")
        assert result == "success"
        assert cb.state == "closed"
