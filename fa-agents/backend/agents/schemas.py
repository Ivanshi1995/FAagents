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


class IPOAnalysisOutput(BaseModel):
    """Structured output for IPO analysis agent."""

    model_config = {"extra": "forbid"}

    industry_position: str = Field(
        description="行业定位分析：所属行业景气度、产业链位置、可比上市公司",
        max_length=300,
    )
    fundraising_evaluation: str = Field(
        description="募投项目评估：资金用途合理性、产能消化预期、回报周期",
        max_length=300,
    )
    financial_compliance: str = Field(
        description="财务合规分析：报表质量、关联交易、内控有效性",
        max_length=300,
    )
    valuation_assessment: str = Field(
        description="发行估值评估：发行PE/PB vs 行业均值、破发风险评估",
        max_length=300,
    )
    risk_factors: List[RiskFactor] = Field(
        description="核心风险点列表，2-5条",
        min_length=2,
        max_length=5,
    )
    listing_prospect: str = Field(
        description="上市前景判断：首日表现预期、长期投资价值",
        max_length=200,
    )
    overall_rating: Literal["bullish", "neutral", "bearish"] = Field(
        description="整体评级：看多/中性/看空"
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1",
    )


class SEOAnalysisOutput(BaseModel):
    """Structured output for SEO (定增) analysis agent."""

    model_config = {"extra": "forbid"}

    purpose_evaluation: str = Field(
        description="定增目的评估：募资用途合理性、与公司战略匹配度",
        max_length=300,
    )
    price_analysis: str = Field(
        description="底价测算分析：发行底价 vs 市价折扣率、历史定增折扣对比",
        max_length=300,
    )
    dilution_impact: str = Field(
        description="摊薄影响测算：EPS摊薄、BPS变化、ROE影响",
        max_length=300,
    )
    lockup_risk: str = Field(
        description="锁定期风险评估：大股东/机构认购比例、解禁抛压评估",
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
        description="置信度评分 0-1",
    )


class PeerValuation(BaseModel):
    """Peer company valuation comparison."""

    model_config = {"extra": "forbid"}

    stock_code: str = Field(description="股票代码")
    stock_name: str = Field(description="股票名称")
    pe_ttm: float = Field(description="PE-TTM")
    pb: float = Field(description="PB")
    market_cap: float = Field(description="市值(亿)")
    relative_position: Literal["above_median", "at_median", "below_median"] = Field(
        description="相对于行业中位数的位置"
    )


class ValuationLinkageOutput(BaseModel):
    """Structured output for valuation linkage analysis agent."""

    model_config = {"extra": "forbid"}

    industry_overview: str = Field(
        description="行业估值概览：当前行业整体估值水平、历史分位、市场情绪",
        max_length=300,
    )
    peer_comparison: str = Field(
        description="同行对标分析：与可比公司在PE/PB/增速维度的对比",
        max_length=300,
    )
    target_valuation: str = Field(
        description="标的估值定位：当前估值在行业中的相对位置、合理性判断",
        max_length=300,
    )
    ipo_pricing_assessment: str = Field(
        description="IPO定价评估：若适用，发行定价 vs 行业均价的合理性",
        max_length=200,
    )
    seo_pricing_assessment: str = Field(
        description="定增定价评估：若适用，定增底价折扣 vs 历史折扣的合理性",
        max_length=200,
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
        description="置信度评分 0-1",
    )
    key_peers: List[PeerValuation] = Field(
        default_factory=list,
        description="关键可比公司估值对比",
    )


class EarningsForecast(BaseModel):
    """Single year earnings forecast."""

    model_config = {"extra": "forbid"}

    year: str = Field(description="预测年份")
    revenue: float = Field(description="预测营收(亿元)")
    net_profit: float = Field(description="预测净利润(亿元)")
    eps: float = Field(description="预测EPS")
    revenue_growth: float = Field(description="营收同比增速(%)")
    profit_growth: float = Field(description="净利润同比增速(%)")


class EarningsForecastOutput(BaseModel):
    """Structured output for earnings forecast agent."""

    model_config = {"extra": "forbid"}

    forecast_years: List[EarningsForecast] = Field(
        description="未来3年盈利预测",
        min_length=1,
        max_length=3,
    )
    forecast_method: str = Field(
        description="预测方法论说明",
        max_length=200,
    )
    consensus_comparison: str = Field(
        description="与市场一致预期对比分析",
        max_length=300,
    )
    expectation_gap: str = Field(
        description="预期差挖掘：我们的预测 vs 一致预期的差异及原因",
        max_length=300,
    )
    key_assumptions: List[str] = Field(
        description="盈利预测核心假设",
        max_length=5,
    )
    risk_factors: List[RiskFactor] = Field(
        description="盈利预测风险点",
        min_length=1,
        max_length=3,
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1",
    )


class ValuationMethod(BaseModel):
    """Single valuation method result."""

    model_config = {"extra": "forbid"}

    method_name: str = Field(description="估值方法名称")
    fair_value_low: float = Field(description="合理估值区间下限")
    fair_value_high: float = Field(description="合理估值区间上限")
    current_value: float = Field(description="当前估值")
    upside_downside: str = Field(description="当前 vs 合理：高估/低估/合理及幅度")
    key_assumptions: str = Field(description="该方法核心假设", max_length=150)


class ValuationPricingOutput(BaseModel):
    """Structured output for valuation pricing agent."""

    model_config = {"extra": "forbid"}

    valuation_methods: List[ValuationMethod] = Field(
        description="多方法估值结果",
        min_length=1,
        max_length=3,
    )
    target_price: float = Field(description="目标价")
    target_price_low: float = Field(description="目标价区间下限")
    target_price_high: float = Field(description="目标价区间上限")
    safety_margin: str = Field(
        description="安全边际评估",
        max_length=150,
    )
    valuation_conclusion: str = Field(
        description="估值综合结论",
        max_length=300,
    )
    risk_factors: List[RiskFactor] = Field(
        description="估值假设风险点",
        min_length=1,
        max_length=3,
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1",
    )


class MoatAssessment(BaseModel):
    """Moat/competitive advantage assessment."""

    model_config = {"extra": "forbid"}

    moat_type: str = Field(description="护城河类型：品牌/成本/网络效应/牌照/技术/规模")
    moat_strength: Literal["strong", "moderate", "weak", "none"] = Field(
        description="护城河强度"
    )
    description: str = Field(description="护城河分析", max_length=200)


class DeepResearchOutput(BaseModel):
    """Structured output for deep research agent."""

    model_config = {"extra": "forbid"}

    moat_analysis: List[MoatAssessment] = Field(
        description="护城河分析",
        min_length=1,
        max_length=4,
    )
    competitive_landscape: str = Field(
        description="竞争格局分析：市占率、CR5、主要竞争对手",
        max_length=400,
    )
    industry_chain: str = Field(
        description="产业链分析：上下游、议价能力、供需格局",
        max_length=400,
    )
    growth_drivers: List[str] = Field(
        description="核心增长驱动因素",
        max_length=4,
    )
    management_quality: str = Field(
        description="管理层质量评估",
        max_length=200,
    )
    esg_assessment: str = Field(
        description="ESG简要评估",
        max_length=150,
    )
    risk_factors: List[RiskFactor] = Field(
        description="深度风险识别",
        min_length=2,
        max_length=5,
    )
    overall_rating: Literal["bullish", "neutral", "bearish"] = Field(
        description="深度研究整体评级"
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1",
    )


class InvestmentRecommendationOutput(BaseModel):
    """Structured output for investment recommendation agent."""

    model_config = {"extra": "forbid"}

    rating: Literal[
        "strong_buy", "buy", "accumulate", "neutral", "reduce", "sell"
    ] = Field(description="投资评级")
    rating_cn: str = Field(description="评级中文名称")
    target_price: float = Field(description="目标价")
    target_price_range: str = Field(description="目标价区间")
    current_price: float = Field(description="当前价格")
    upside_potential: str = Field(description="上涨空间/下跌风险评估")
    investment_horizon: Literal["short_term", "medium_term", "long_term"] = Field(
        description="投资时间维度"
    )
    core_logic: List[str] = Field(
        description="核心投资逻辑 3-5条",
        min_length=2,
        max_length=5,
    )
    key_risks: List[str] = Field(
        description="关键风险点 3-5条",
        min_length=2,
        max_length=5,
    )
    position_suggestion: str = Field(
        description="仓位建议",
        max_length=100,
    )
    risk_level: Literal["low", "medium", "high"] = Field(description="风险等级")
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="综合置信度 0-1",
    )


__all__ = [
    "RiskFactor",
    "FundamentalAnalysisOutput",
    "NewsItem",
    "SentimentAnalysisOutput",
    "ViewpointOutput",
    "StrategistOutput",
    "IPOAnalysisOutput",
    "SEOAnalysisOutput",
    "PeerValuation",
    "ValuationLinkageOutput",
    "EarningsForecast",
    "EarningsForecastOutput",
    "ValuationMethod",
    "ValuationPricingOutput",
    "MoatAssessment",
    "DeepResearchOutput",
    "InvestmentRecommendationOutput",
]
