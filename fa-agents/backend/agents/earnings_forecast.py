"""Earnings forecast agent.

Generates forward-looking earnings forecasts based on historical financial data,
industry trends, and consensus expectations. Identifies expectation gaps
between our forecast and market consensus.
"""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import EarningsForecastOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class EarningsForecastAgent(BaseAgent):
    """盈利预测Agent：基于历史财务数据做未来3年盈利预测"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="earnings_forecast_agent",
            role="盈利预测分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行盈利预测分析"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取历史财务数据
        financial = data_manager.get_financial_data(stock_code)
        if not financial:
            return {
                "earnings_forecast": "[财务数据不足，无法生成盈利预测]",
                "earnings_forecast_structured": None,
                "status": "running",
            }

        financial = TextProcessor.compress_financial_data(financial)

        # 获取一致预期（如有）
        consensus = data_manager.get_consensus_expectation(stock_code)
        consensus_text = "暂无一致预期数据"
        if consensus:
            consensus_text = json.dumps(consensus, ensure_ascii=False, indent=2)

        # 获取研报（用于参考分析师观点）
        reports = data_manager.get_research_reports(stock_code, limit=5)
        reports_summary = "暂无研报数据"
        if reports:
            reports_summary = self._summarize_reports(reports)

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="盈利预测分析师",
            task="基于历史财务数据和行业趋势，完成未来3年盈利预测",
            rules="1.数据驱动 2.方法论清晰 3.明确假设 4.对比一致预期",
            max_tokens=600,
        )

        user_prompt = f"""股票：{stock_name} ({stock_code})

【历史财务数据】
{json.dumps(financial, ensure_ascii=False, indent=2)}

【市场一致预期】
{consensus_text}

【近期机构研报摘要】
{reports_summary}

请完成盈利预测分析：
1. 未来3年营收、净利润、EPS预测
2. 预测方法论（趋势外推/行业增速锚定/管理层指引等）
3. 与市场一致预期对比
4. 预期差挖掘（我们的预测 vs 一致预期的差异及原因）
5. 核心假设与风险点

要求：数据驱动，逻辑自洽，≤600字。"""

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=EarningsForecastOutput,
                max_tokens=2500,
            )
            return {
                "earnings_forecast": self._format_forecast_text(result),
                "earnings_forecast_structured": result.model_dump(),
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "earnings_forecast": analysis,
                "earnings_forecast_structured": None,
                "status": "running",
            }

    @staticmethod
    def _summarize_reports(reports: list) -> str:
        """Summarize research reports for prompt context."""
        lines = []
        for r in reports[:5]:
            organ = r.get("organ", "")
            rating = r.get("rating", "")
            target = r.get("target_price", "")
            target_str = f"目标价{target}" if target else ""
            lines.append(f"- {organ}：评级{rating} {target_str}")
        return "\n".join(lines) if lines else "暂无研报数据"

    @staticmethod
    def _format_forecast_text(result: EarningsForecastOutput) -> str:
        """Format structured forecast as readable text."""
        forecast_lines = []
        for f in result.forecast_years:
            forecast_lines.append(
                f"  {f.year}年：营收{f.revenue:.1f}亿(+{f.revenue_growth:.1f}%)，"
                f"净利润{f.net_profit:.1f}亿(+{f.profit_growth:.1f}%)，EPS{f.eps:.2f}"
            )

        assumptions_text = "\n".join([f"  • {a}" for a in result.key_assumptions])
        risk_text = "\n".join([
            f"  • [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])

        forecast_block = "\n".join(forecast_lines)
        return f"""【未来3年盈利预测】
{forecast_block}

【预测方法论】{result.forecast_method}

【一致预期对比】{result.consensus_comparison}

【预期差挖掘】{result.expectation_gap}

【核心假设】
{assumptions_text}

【预测风险】
{risk_text}

【置信度】{result.confidence_score:.0%}"""
