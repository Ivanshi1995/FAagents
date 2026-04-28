"""IPO analysis agent for primary market research."""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import IPOAnalysisOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class IPOAgent(BaseAgent):
    """IPO深度分析Agent"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="ipo_agent",
            role="一级市场IPO分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行IPO分析，返回结构化输出"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取IPO数据
        ipo_data = data_manager.get_ipo_detail(stock_code)
        if not ipo_data:
            # 尝试从pipeline中查找
            pipeline = data_manager.get_ipo_pipeline()
            if pipeline:
                for item in pipeline:
                    if item.get("company_name") == stock_name or item.get("stock_short_name") == stock_name:
                        ipo_data = item
                        break

        if not ipo_data:
            return {
                "ipo_analysis": "[IPO数据获取失败]",
                "status": "running",
                "ipo_structured": None,
            }

        # 获取可比上市公司数据（同行业）
        comparable_data = self._get_comparable_data(ipo_data)

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="一级市场IPO分析师",
            task="基于IPO申报数据完成IPO深度分析",
            rules="1.行业定位与可比公司分析 2.募投项目评估 3.财务合规分析 4.发行估值评估 5.上市前景判断",
            max_tokens=500,
        )

        user_prompt = self._build_prompt(stock_name, ipo_data, comparable_data)

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=IPOAnalysisOutput,
                max_tokens=2000,
            )
            return {
                "ipo_analysis": self._format_analysis_text(result),
                "ipo_structured": result.model_dump(),
                "ipo_data": ipo_data,
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            # 降级到文本模式
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "ipo_analysis": analysis,
                "ipo_structured": None,
                "ipo_data": ipo_data,
                "status": "running",
            }

    def _build_prompt(self, stock_name: str, ipo_data: Dict, comparable_data: Dict) -> str:
        """构建用户提示词"""
        return f"""企业：{stock_name}

IPO申报数据：
{json.dumps(ipo_data, ensure_ascii=False, indent=2)}

可比上市公司数据（如有）：
{json.dumps(comparable_data, ensure_ascii=False, indent=2) if comparable_data else "暂无"}

请完成IPO深度分析，输出：
1. 行业定位：所属行业景气度、产业链位置、可比上市公司
2. 募投项目评估：资金用途合理性、产能消化预期、回报周期
3. 财务合规：报表质量、关联交易、内控有效性
4. 发行估值：发行PE/PB vs 行业均值、破发风险评估
5. 核心风险点（2-5条）
6. 上市前景判断

要求：数据驱动，客观中立，≤500字。"""

    def _get_comparable_data(self, ipo_data: Dict) -> Dict:
        """获取可比上市公司数据."""
        # 简化实现：获取同行业已上市公司的基本财务数据
        # 实际实现中可以通过行业分类获取可比公司列表
        return {}

    @staticmethod
    def _format_analysis_text(result: IPOAnalysisOutput) -> str:
        """将结构化结果格式化为可读文本"""
        risk_text = "\n".join([
            f"- [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])
        return f"""【行业定位】{result.industry_position}

【募投项目】{result.fundraising_evaluation}

【财务合规】{result.financial_compliance}

【发行估值】{result.valuation_assessment}

【上市前景】{result.listing_prospect}

【风险因素】
{risk_text}

【整体评级】{result.overall_rating} (置信度: {result.confidence_score:.0%})"""
