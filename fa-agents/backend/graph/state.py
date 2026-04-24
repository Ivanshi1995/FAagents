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

    # Agent analysis results
    fundamental_analysis: Optional[str]
    sentiment_analysis: Optional[str]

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

    # Structured analysis data (AGENT-04)
    fundamental_structured: Optional[Dict[str, Any]]
    sentiment_structured: Optional[Dict[str, Any]]
    strategist_structured: Optional[Dict[str, Any]]
