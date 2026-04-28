from typing import Optional

from langgraph.graph import StateGraph, END

from graph.state import ResearchState
from graph.nodes import create_nodes
from utils.token_tracker import TokenTracker


def build_research_graph(tracker: TokenTracker = None, llm_provider: Optional[str] = None):
    """构建投研工作流图 - 串行执行避免并发冲突"""
    if tracker is None:
        tracker = TokenTracker()

    nodes = create_nodes(tracker, llm_provider=llm_provider)

    # 创建状态图
    workflow = StateGraph(ResearchState)

    # 添加节点
    workflow.add_node("router", nodes["router"])
    workflow.add_node("fundamental", nodes["fundamental"])
    workflow.add_node("sentiment", nodes["sentiment"])
    workflow.add_node("valuation_linkage", nodes["valuation_linkage"])
    workflow.add_node("earnings_forecast", nodes["earnings_forecast"])
    workflow.add_node("valuation_pricing", nodes["valuation_pricing"])
    workflow.add_node("deep_research", nodes["deep_research"])
    workflow.add_node("strategist", nodes["strategist"])
    workflow.add_node("investment_recommendation", nodes["investment_recommendation"])
    workflow.add_node("ipo", nodes["ipo"])
    workflow.add_node("seo", nodes["seo"])
    workflow.add_node("report", nodes["report"])

    # 设置入口
    workflow.set_entry_point("router")

    # 根据任务类型路由到不同分析链
    def route_by_task_type(state: ResearchState) -> str:
        task_type = state.get("task_type", "stock_research")
        if task_type == "ipo_research":
            return "ipo"
        elif task_type == "seo_research":
            return "seo"
        else:
            # 默认：二级市场个股投研
            return "fundamental"

    # 从router根据任务类型分流
    workflow.add_conditional_edges("router", route_by_task_type)

    # ============================================
    # 二级市场流程：基本面 → 舆情 → 估值联动 → 盈利预测 → 估值定价 → 深度研究 → 推演 → 投资建议 → 报告
    # ============================================
    workflow.add_edge("fundamental", "sentiment")
    workflow.add_edge("sentiment", "valuation_linkage")
    workflow.add_edge("valuation_linkage", "earnings_forecast")
    workflow.add_edge("earnings_forecast", "valuation_pricing")
    workflow.add_edge("valuation_pricing", "deep_research")
    workflow.add_edge("deep_research", "strategist")
    workflow.add_edge("strategist", "investment_recommendation")
    workflow.add_edge("investment_recommendation", "report")

    # ============================================
    # IPO流程：IPO分析 → 估值联动 → 盈利预测 → 估值定价 → 深度研究 → 推演 → 投资建议 → 报告
    # ============================================
    workflow.add_edge("ipo", "valuation_linkage")

    # ============================================
    # SEO流程：定增分析 → 估值联动 → 盈利预测 → 估值定价 → 深度研究 → 推演 → 投资建议 → 报告
    # ============================================
    workflow.add_edge("seo", "valuation_linkage")

    # 共享后续流程（IPO/SEO也走完整研究链）
    workflow.add_edge("report", END)

    # 编译（不使用检查点，简化MVP）
    graph = workflow.compile()

    return graph
