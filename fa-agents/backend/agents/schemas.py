"""Pydantic schemas for agent structured outputs."""

from __future__ import annotations

from typing import Any, Dict, List, Literal

from pydantic import BaseModel, Field


class RiskFactor(BaseModel):
    """Individual risk factor."""

    model_config = {"extra": "forbid"}

    category: Literal["financial", "operational", "market", "regulatory"] = Field(
        description="风险类别"
    )
    description: str = Field(
        description="风险描述",
        max_length=200,
    )
    severity: Literal["low", "medium", "high"] = Field(
        description="严重程度"
    )


class FundamentalAnalysisOutput(BaseModel):
    """Structured output for fundamental analysis agent."""

    model_config = {"extra": "forbid"}

    revenue_analysis: str = Field(
        description="营收增长分析，包含同比环比变化",
        max_length=300,
    )
    profit_quality: str = Field(
        description="盈利质量评估，关注扣非净利润",
        max_length=300,
    )
    valuation_assessment: str = Field(
        description="估值合理性判断，PE/PB/PS分析",
        max_length=300,
    )
    risk_factors: List[RiskFactor] = Field(
        description="核心风险点列表，2-5条",
        min_length=2,
        max_length=5,
    )
    overall_rating: Literal["bullish", "neutral", "bearish"] = Field(
        description="整体评级：看多/中性/看空"
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1，基于数据完整度"
    )
    key_metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="关键财务指标原始数据"
    )


class NewsItem(BaseModel):
    """Individual news item summary."""

    model_config = {"extra": "forbid"}

    title: str = Field(max_length=100)
    sentiment_score: int = Field(
        ge=-5,
        le=5,
        description="情绪打分 -5到+5"
    )
    key_event: bool = Field(
        description="是否为关键催化事件"
    )


class SentimentAnalysisOutput(BaseModel):
    """Structured output for sentiment analysis agent."""

    model_config = {"extra": "forbid"}

    news_summary: List[NewsItem] = Field(
        description="新闻要点摘要，3-5条",
        min_length=3,
        max_length=5,
    )
    overall_sentiment_score: int = Field(
        ge=-5,
        le=5,
        description="整体市场情绪打分 -5到+5，0为中性"
    )
    market_mood: Literal["optimistic", "neutral", "pessimistic"] = Field(
        description="市场整体情绪"
    )
    key_catalysts: List[str] = Field(
        description="关键催化事件",
        max_length=3,
    )
    risk_signals: List[str] = Field(
        description="潜在风险信号",
        max_length=3,
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1"
    )


class ViewpointOutput(BaseModel):
    """Single viewpoint (bull/bear/neutral)."""

    model_config = {"extra": "forbid"}

    stance: Literal["bull", "bear", "neutral"] = Field(
        description="立场"
    )
    thesis: str = Field(
        description="核心逻辑",
        max_length=200,
    )
    key_arguments: List[str] = Field(
        description="核心论据，2-3条",
        min_length=1,
        max_length=3,
    )
    confidence: Literal["high", "medium", "low"] = Field(
        description="置信度"
    )


class StrategistOutput(BaseModel):
    """Structured output for strategist agent."""

    model_config = {"extra": "forbid"}

    bull_view: ViewpointOutput = Field(
        description="看多观点"
    )
    bear_view: ViewpointOutput = Field(
        description="看空观点"
    )
    neutral_view: ViewpointOutput = Field(
        description="中性观点"
    )
    final_conclusion: str = Field(
        description="综合结论",
        max_length=300,
    )
    risk_level: Literal["low", "medium", "high"] = Field(
        description="风险评级"
    )
    key_assumptions: List[str] = Field(
        description="关键假设与监测指标",
        max_length=3,
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="综合置信度"
    )


__all__ = [
    "RiskFactor",
    "FundamentalAnalysisOutput",
    "NewsItem",
    "SentimentAnalysisOutput",
    "ViewpointOutput",
    "StrategistOutput",
]
