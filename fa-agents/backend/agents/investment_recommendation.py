"""Investment recommendation agent.

Synthesizes all research outputs into a standardized investment recommendation:
- Clear rating (strong_buy/buy/accumulate/neutral/reduce/sell)
- Target price with upside/downside
- Core investment logic and key risks
- Position sizing suggestion and time horizon
"""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import InvestmentRecommendationOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class InvestmentRecommendationAgent(BaseAgent):
    """投资建议Agent：整合全维度研究，输出标准化投资建议"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="investment_recommendation_agent",
            role="投资总监",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行投资建议整合分析"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 收集所有研究成果
        fundamental = state.get("fundamental_analysis", "")
        sentiment = state.get("sentiment_analysis", "")
        valuation_linkage = state.get("valuation_linkage", "")
        earnings_forecast = state.get("earnings_forecast", "")
        valuation_pricing = state.get("valuation_pricing", "")
        deep_research = state.get("deep_research", "")
        strategist = state.get("strategist_structured")

        # 获取当前股价
        price_df = data_manager.get_daily_price(stock_code, days=5)
        current_price = None
        if price_df is not None and hasattr(price_df, "iloc"):
            close_col = next(
                (c for c in price_df.columns if "收盘" in c or "close" in c.lower()),
                None,
            )
            if close_col:
                current_price = float(price_df.iloc[-1][close_col])

        # 获取目标价（如有）
        target_price = state.get("target_price")

        # 构建研究输入摘要
        research_inputs = []
        if fundamental:
            research_inputs.append(f"【基本面分析】\n{fundamental[:400]}")
        if sentiment:
            research_inputs.append(f"【舆情分析】\n{sentiment[:300]}")
        if valuation_linkage:
            research_inputs.append(f"【估值联动】\n{valuation_linkage[:300]}")
        if earnings_forecast:
            research_inputs.append(f"【盈利预测】\n{earnings_forecast[:300]}")
        if valuation_pricing:
            research_inputs.append(f"【估值定价】\n{valuation_pricing[:300]}")
        if deep_research:
            research_inputs.append(f"【深度研究】\n{deep_research[:300]}")

        if not research_inputs:
            return {
                "investment_recommendation": "[研究数据不足，无法生成投资建议]",
                "investment_recommendation_structured": None,
                "status": "running",
            }

        research_text = "\n\n".join(research_inputs)

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="投资总监",
            task="整合全维度研究成果，输出标准化个股投资建议",
            rules="1.评级明确 2.目标价有据 3.逻辑清晰 4.风险充分 5.建议具体",
            max_tokens=600,
        )

        user_prompt = f"""股票：{stock_name} ({stock_code})
当前股价：{current_price if current_price else "暂无"}
估值目标价：{target_price if target_price else "暂无"}

【全维度研究摘要】
{research_text}

请输出标准化投资建议：
1. 投资评级（强烈买入/买入/增持/中性/减持/卖出）
2. 目标价及目标区间
3. 当前价格 vs 目标价：上涨空间/下跌风险
4. 投资时间维度（短期/中期/长期）
5. 核心投资逻辑 3-5条
6. 关键风险点 3-5条
7. 仓位建议（重仓/标配/轻仓/回避）
8. 风险等级（低/中/高）

要求：逻辑自洽，数据支撑，明确果断，≤500字。"""

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=InvestmentRecommendationOutput,
                max_tokens=2500,
            )
            return {
                "investment_recommendation": self._format_recommendation_text(result),
                "investment_recommendation_structured": result.model_dump(),
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "investment_recommendation": analysis,
                "investment_recommendation_structured": None,
                "status": "running",
            }

    @staticmethod
    def _format_recommendation_text(result: InvestmentRecommendationOutput) -> str:
        """Format structured recommendation as readable text."""
        logic_text = "\n".join([f"  {i+1}. {l}" for i, l in enumerate(result.core_logic)])
        risk_text = "\n".join([f"  {i+1}. {r}" for i, r in enumerate(result.key_risks)])

        horizon_cn = {
            "short_term": "短期（1-3个月）",
            "medium_term": "中期（3-12个月）",
            "long_term": "长期（1年以上）",
        }.get(result.investment_horizon, result.investment_horizon)

        return f"""【投资评级】{result.rating_cn}

【目标价】{result.target_price:.2f}元
【目标区间】{result.target_price_range}
【当前价格】{result.current_price:.2f}元
【空间评估】{result.upside_potential}

【投资时间维度】{horizon_cn}

【核心投资逻辑】
{logic_text}

【关键风险】
{risk_text}

【仓位建议】{result.position_suggestion}
【风险等级】{result.risk_level}风险

【综合置信度】{result.confidence_score:.0%}"""
