from typing import TypedDict, Optional, List, Dict, Any


class ResearchState(TypedDict):
    """LangGraph state definition.

    Structured fields (*_structured) contain validated Pydantic model dumps
    from agents when structured output is successful. They are None when
    agents fall back to text mode.
    """

    # Task info
    task_id: str
    stock_code: str
    stock_name: str
    task_type: str  # stock_research, daily_report

    # Raw data
    financial_data: Optional[Dict[str, Any]]
    price_data: Optional[List[Dict]]
    news_data: Optional[List[Dict]]
    market_sentiment: Optional[Dict[str, Any]]

    # Primary market data
    ipo_data: Optional[Dict[str, Any]]
    seo_data: Optional[Dict[str, Any]]

    # Agent analysis results
    fundamental_analysis: Optional[str]
    sentiment_analysis: Optional[str]
    ipo_analysis: Optional[str]
    seo_analysis: Optional[str]
    valuation_linkage: Optional[str]

    # Debate and conclusion
    bull_view: Optional[str]
    bear_view: Optional[str]
    neutral_view: Optional[str]
    final_conclusion: Optional[str]
    risk_level: Optional[str]

    # Output
    report: Optional[str]
    report_markdown: Optional[str]

    # Tracking
    token_usage: int
    status: str  # pending, running, completed, failed
    error: Optional[str]

    # Phase 10: Deep research
    earnings_forecast: Optional[str]
    earnings_forecast_structured: Optional[Dict[str, Any]]
    valuation_pricing: Optional[str]
    valuation_pricing_structured: Optional[Dict[str, Any]]
    target_price: Optional[float]
    deep_research: Optional[str]
    deep_research_structured: Optional[Dict[str, Any]]
    investment_recommendation: Optional[str]
    investment_recommendation_structured: Optional[Dict[str, Any]]

    # Structured analysis data (AGENT-04)
    fundamental_structured: Optional[Dict[str, Any]]
    sentiment_structured: Optional[Dict[str, Any]]
    strategist_structured: Optional[Dict[str, Any]]
    ipo_structured: Optional[Dict[str, Any]]
    seo_structured: Optional[Dict[str, Any]]
    valuation_linkage_structured: Optional[Dict[str, Any]]
    peer_data: Optional[Dict[str, Any]]
