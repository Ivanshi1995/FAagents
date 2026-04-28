from typing import Dict, Any, Optional
from langgraph.graph import END

from agents.router import RouterAgent
from agents.fundamental import FundamentalAgent
from agents.sentiment import SentimentAgent
from agents.strategist import StrategistAgent
from agents.ipo import IPOAgent
from agents.seo import SEOAgent
from agents.valuation_linkage import ValuationLinkageAgent
from agents.earnings_forecast import EarningsForecastAgent
from agents.valuation_pricing import ValuationPricingAgent
from agents.deep_research import DeepResearchAgent
from agents.investment_recommendation import InvestmentRecommendationAgent
from utils.token_tracker import TokenTracker


def create_nodes(tracker: TokenTracker, llm_provider: Optional[str] = None):
    """创建LangGraph节点"""

    router = RouterAgent(tracker, llm_provider=llm_provider)
    fundamental = FundamentalAgent(tracker, llm_provider=llm_provider)
    sentiment = SentimentAgent(tracker, llm_provider=llm_provider)
    strategist = StrategistAgent(tracker, llm_provider=llm_provider)
    ipo = IPOAgent(tracker, llm_provider=llm_provider)
    seo = SEOAgent(tracker, llm_provider=llm_provider)
    valuation_linkage = ValuationLinkageAgent(tracker, llm_provider=llm_provider)
    earnings_forecast = EarningsForecastAgent(tracker, llm_provider=llm_provider)
    valuation_pricing = ValuationPricingAgent(tracker, llm_provider=llm_provider)
    deep_research = DeepResearchAgent(tracker, llm_provider=llm_provider)
    investment_recommendation = InvestmentRecommendationAgent(tracker, llm_provider=llm_provider)

    def node_router(state: Dict[str, Any]) -> Dict[str, Any]:
        """路由节点：初始化任务"""
        return router.run(state)

    def node_fundamental(state: Dict[str, Any]) -> Dict[str, Any]:
        """基本面分析节点"""
        return fundamental.run(state)

    def node_sentiment(state: Dict[str, Any]) -> Dict[str, Any]:
        """舆情分析节点"""
        return sentiment.run(state)

    def node_strategist(state: Dict[str, Any]) -> Dict[str, Any]:
        """推演决策节点"""
        return strategist.run(state)

    def node_ipo(state: Dict[str, Any]) -> Dict[str, Any]:
        """IPO分析节点"""
        return ipo.run(state)

    def node_seo(state: Dict[str, Any]) -> Dict[str, Any]:
        """定增分析节点"""
        return seo.run(state)

    def node_valuation_linkage(state: Dict[str, Any]) -> Dict[str, Any]:
        """估值联动分析节点"""
        return valuation_linkage.run(state)

    def node_earnings_forecast(state: Dict[str, Any]) -> Dict[str, Any]:
        """盈利预测节点"""
        return earnings_forecast.run(state)

    def node_valuation_pricing(state: Dict[str, Any]) -> Dict[str, Any]:
        """估值定价节点"""
        return valuation_pricing.run(state)

    def node_deep_research(state: Dict[str, Any]) -> Dict[str, Any]:
        """个股深度研究节点"""
        return deep_research.run(state)

    def node_investment_recommendation(state: Dict[str, Any]) -> Dict[str, Any]:
        """投资建议节点"""
        return investment_recommendation.run(state)

    def node_report(state: Dict[str, Any]) -> Dict[str, Any]:
        """报告生成节点"""
        from report.generator import ReportGenerator
        generator = ReportGenerator()
        report = generator.generate(state)
        return {
            "report": report,
            "report_markdown": report,
            "status": "completed",
        }

    def node_error(state: Dict[str, Any]) -> Dict[str, Any]:
        """错误处理节点"""
        return {
            "status": "failed",
            "error": state.get("error", "未知错误"),
        }

    return {
        "router": node_router,
        "fundamental": node_fundamental,
        "sentiment": node_sentiment,
        "strategist": node_strategist,
        "ipo": node_ipo,
        "seo": node_seo,
        "valuation_linkage": node_valuation_linkage,
        "earnings_forecast": node_earnings_forecast,
        "valuation_pricing": node_valuation_pricing,
        "deep_research": node_deep_research,
        "investment_recommendation": node_investment_recommendation,
        "report": node_report,
        "error": node_error,
    }
