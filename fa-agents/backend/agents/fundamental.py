from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import FundamentalAnalysisOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class FundamentalAgent(BaseAgent):
    """基本面深度研究Agent"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="fundamental_agent",
            role="A股基本面分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行基本面分析，返回结构化输出"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取数据
        financial = data_manager.get_financial_data(stock_code)
        if not financial:
            return {
                "fundamental_analysis": "[财务数据获取失败]",
                "status": "running",
                "fundamental_structured": None,
            }

        # 压缩数据
        financial = TextProcessor.compress_financial_data(financial)

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="A股基本面分析师",
            task="基于财务数据完成基本面分析",
            rules="1.核心财务指标拆解 2.盈利质量分析 3.估值评估 4.风险点",
            max_tokens=500,
        )

        user_prompt = self._build_prompt(stock_name, financial)

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=FundamentalAnalysisOutput,
                max_tokens=2000,
            )
            return {
                "fundamental_analysis": self._format_analysis_text(result),
                "fundamental_structured": result.model_dump(),
                "financial_data": financial,
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            # 降级到文本模式
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "fundamental_analysis": analysis,
                "fundamental_structured": None,
                "financial_data": financial,
                "status": "running",
            }

    def _build_prompt(self, stock_name: str, financial: Dict) -> str:
        """构建用户提示词"""
        return f"""股票：{stock_name}

财务数据（单位：亿元）：
{json.dumps(financial, ensure_ascii=False, indent=2)}

请完成基本面分析，输出：
1. 核心财务指标概览（营收、净利润、ROE、毛利率）
2. 盈利质量与成长性评估
3. 估值合理性判断
4. 核心风险点

要求：数据驱动，客观中立，≤500字。"""

    @staticmethod
    def _format_analysis_text(result: FundamentalAnalysisOutput) -> str:
        """将结构化结果格式化为可读文本"""
        risk_text = "\n".join([
            f"- [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])
        return f"""【营收分析】{result.revenue_analysis}

【盈利质量】{result.profit_quality}

【估值评估】{result.valuation_assessment}

【风险因素】
{risk_text}

【整体评级】{result.overall_rating} (置信度: {result.confidence_score:.0%})"""
