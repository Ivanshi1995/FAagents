from typing import Any, Dict, Optional
import uuid

from agents.base import BaseAgent
from data.data_manager import data_manager


# 常用股票名称映射（MVP简化，避免API调用失败）
STOCK_NAME_MAP = {
    "000001.SZ": "平安银行",
    "000002.SZ": "万科A",
    "600519.SH": "贵州茅台",
    "300750.SZ": "宁德时代",
    "000858.SZ": "五粮液",
    "002594.SZ": "比亚迪",
    "600036.SH": "招商银行",
    "601318.SH": "中国平安",
    "600900.SH": "长江电力",
    "000333.SZ": "美的集团",
}


# Compatible with refactored BaseAgent (Phase 1)
# Uses inherited _call_llm() with LangChain interface


class RouterAgent(BaseAgent):
    """任务路由调度Agent"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="router_agent",
            role="任务调度员",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务路由和初始化"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name")

        # 优先使用传入的名称，其次查映射表，最后尝试API
        if not stock_name or stock_name == stock_code:
            stock_name = STOCK_NAME_MAP.get(stock_code)
            if not stock_name:
                try:
                    basic = data_manager.get_stock_basic(stock_code)
                    stock_name = basic.get("name", stock_code) if basic else stock_code
                except Exception:
                    stock_name = stock_code

        # 获取行情数据（保存足够天数用于图表生成）
        price_df = data_manager.get_daily_price(stock_code, days=60)
        price_data = None
        if price_df is not None:
            price_data = price_df.to_dict("records")

        return {
            "task_id": state.get("task_id", str(uuid.uuid4())[:8]),
            "stock_name": stock_name,
            "price_data": price_data,
            "status": "running",
        }
