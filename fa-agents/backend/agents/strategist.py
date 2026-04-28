from typing import Any, Dict, Optional

from agents.base import BaseAgent
from agents.schemas import StrategistOutput
from utils.text_processor import TextProcessor


class StrategistAgent(BaseAgent):
    """投研推演&结论Agent：生成结构化三方观点并汇总结论"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="strategist_agent",
            role="投研总监",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行推演分析：生成结构化三方观点+最终结论"""
        stock_name = state.get("stock_name", state["stock_code"])
        task_type = state.get("task_type", "stock_research")

        # 根据任务类型收集输入分析
        fundamental = state.get("fundamental_analysis", "")
        sentiment = state.get("sentiment_analysis", "")
        ipo_analysis = state.get("ipo_analysis", "")
        seo_analysis = state.get("seo_analysis", "")
        valuation_linkage = state.get("valuation_linkage", "")

        # 构建分析输入文本
        analysis_sections = []
        if fundamental:
            analysis_sections.append(f"【基本面分析】\n{fundamental[:800]}")
        if sentiment:
            analysis_sections.append(f"【舆情分析】\n{sentiment[:800]}")
        if ipo_analysis:
            analysis_sections.append(f"【IPO分析】\n{ipo_analysis[:800]}")
        if seo_analysis:
            analysis_sections.append(f"【定增分析】\n{seo_analysis[:800]}")
        if valuation_linkage:
            analysis_sections.append(f"【估值联动分析】\n{valuation_linkage[:600]}")

        if not analysis_sections:
            return {
                "final_conclusion": "[分析数据不足，无法生成结论]",
                "status": "running",
                "strategist_structured": None,
            }

        analysis_text = "\n\n".join(analysis_sections)

        # 根据任务类型调整任务描述
        task_desc = "生成结构化投研结论"
        if valuation_linkage:
            task_desc += "（含估值联动分析）"
        if task_type == "ipo_research":
            task_desc = "基于IPO分析，生成结构化投研结论"
        elif task_type == "seo_research":
            task_desc = "基于定增分析，生成结构化投研结论"

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="投研总监",
            task=task_desc,
            rules="1.三方观点独立 2.逻辑自洽 3.标注置信度 4.明确风险评级",
            max_tokens=600,
        )

        user_prompt = f"""股票：{stock_name}

{analysis_text}

请生成结构化投研结论，包含：
1. 看多观点（核心逻辑+论据+置信度）
2. 看空观点（核心逻辑+论据+置信度）
3. 中性观点（核心逻辑+论据+置信度）
4. 综合结论（≤200字）
5. 风险评级（低/中/高）
6. 关键假设与监测指标"""

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=StrategistOutput,
                max_tokens=2500,
            )
            return {
                "bull_view": self._format_viewpoint(result.bull_view),
                "bear_view": self._format_viewpoint(result.bear_view),
                "neutral_view": self._format_viewpoint(result.neutral_view),
                "final_conclusion": result.final_conclusion,
                "risk_level": result.risk_level,
                "strategist_structured": result.model_dump(),
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            # 降级到旧的两阶段文本模式
            views = self._generate_views_text(stock_name, analysis_text)
            conclusion = self._summarize_conclusion_text(stock_name, views)
            return {
                "bull_view": views["bull"],
                "bear_view": views["bear"],
                "neutral_view": views["neutral"],
                "final_conclusion": conclusion["conclusion"],
                "risk_level": conclusion["risk_level"],
                "strategist_structured": None,
                "status": "running",
            }

    @staticmethod
    def _format_viewpoint(viewpoint) -> str:
        """格式化观点为可读文本"""
        args_text = "\n".join([f"  • {arg}" for arg in viewpoint.key_arguments])
        return f"""【{viewpoint.stance.upper()}】{viewpoint.thesis}
置信度: {viewpoint.confidence}
论据:
{args_text}"""

    def _generate_views_text(self, stock_name: str, analysis_text: str) -> Dict[str, str]:
        """旧版文本观点生成（降级用）"""
        system_prompt = TextProcessor.format_prompt(
            role="投研总监",
            task="基于分析数据，生成看多/看空/中性三方观点",
            rules="1.每方观点独立 2.逻辑自洽 3.标注核心论据",
            max_tokens=600,
        )

        user_prompt = f"""股票：{stock_name}

{analysis_text}

请生成三方观点，格式：
【看多】核心逻辑+论据（≤150字）
【看空】核心逻辑+论据（≤150字）
【中性】核心逻辑+论据（≤150字）
"""

        response = self._call_llm(system_prompt, user_prompt, max_tokens=2000)

        # 解析三方观点
        views = {"bull": "", "bear": "", "neutral": ""}
        current_key = None
        for line in response.split("\n"):
            line = line.strip()
            if "看多" in line or "bull" in line.lower():
                current_key = "bull"
            elif "看空" in line or "bear" in line.lower():
                current_key = "bear"
            elif "中性" in line or "neutral" in line.lower():
                current_key = "neutral"
            elif current_key and line:
                views[current_key] += line + "\n"

        # 兜底：如果解析失败，用原始响应
        if not any(views.values()):
            views["bull"] = response[:300]
            views["bear"] = "[解析失败]"
            views["neutral"] = "[解析失败]"

        return views

    def _summarize_conclusion_text(self, stock_name: str, views: Dict[str, str]) -> Dict[str, str]:
        """旧版文本结论生成（降级用）"""
        system_prompt = TextProcessor.format_prompt(
            role="投研总监",
            task="综合三方观点，输出最终投研结论",
            rules="1.综合评估 2.明确立场 3.风险评级 4.关键假设",
            max_tokens=400,
        )

        user_prompt = f"""股票：{stock_name}

【看多观点】
{views['bull']}

【看空观点】
{views['bear']}

【中性观点】
{views['neutral']}

请输出：
1. 综合结论（≤200字）
2. 风险评级（低/中/高）
3. 关键假设与监测指标
"""

        response = self._call_llm(system_prompt, user_prompt, max_tokens=1500)

        # 解析风险等级
        risk_level = "中"
        if "低" in response:
            risk_level = "低"
        elif "高" in response:
            risk_level = "高"

        return {
            "conclusion": response,
            "risk_level": risk_level,
        }
