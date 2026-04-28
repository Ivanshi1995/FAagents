"""Deep research agent.

Provides qualitative depth beyond financial metrics:
- Moat/competitive advantage analysis
- Competitive landscape and market share
- Industry chain (upstream/downstream) analysis
- Growth drivers and risk factors
- Management quality assessment
"""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import DeepResearchOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class DeepResearchAgent(BaseAgent):
    """个股深度研究Agent：护城河、竞争格局、产业链、驱动因素"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="deep_research_agent",
            role="个股深度研究员",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行个股深度研究分析"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取数据
        financial = data_manager.get_financial_data(stock_code)
        shareholders = data_manager.get_shareholders(stock_code, limit=10)
        reports = data_manager.get_research_reports(stock_code, limit=5)
        valuation_linkage = state.get("valuation_linkage_structured")

        # 获取行业信息
        linkage_data = data_manager.get_valuation_linkage(stock_code)
        industry = "未知"
        if linkage_data:
            industry = linkage_data.get("industry", "未知")

        # 压缩财务数据
        financial_text = "暂无财务数据"
        if financial:
            financial_text = json.dumps(
                TextProcessor.compress_financial_data(financial),
                ensure_ascii=False,
                indent=2,
            )

        # 股东信息摘要
        shareholders_text = "暂无股东数据"
        if shareholders:
            shareholders_text = self._summarize_shareholders(shareholders)

        # 研报摘要
        reports_text = "暂无研报数据"
        if reports:
            reports_text = self._summarize_reports(reports)

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="个股深度研究员",
            task="基于财务、股东、研报、行业数据，完成个股深度定性研究",
            rules="1.护城河分析 2.竞争格局 3.产业链 4.增长驱动 5.管理层评估",
            max_tokens=600,
        )

        user_prompt = f"""股票：{stock_name} ({stock_code})
所属行业：{industry}

【财务数据摘要】
{financial_text}

【十大流通股东】
{shareholders_text}

【近期机构研报】
{reports_text}

请完成个股深度研究分析：
1. 护城河分析：类型（品牌/成本/网络效应/牌照/技术/规模）、强度评估
2. 竞争格局：市占率、CR5、主要竞争对手对比
3. 产业链分析：上下游关系、议价能力、供需格局
4. 核心增长驱动因素（3-5条）
5. 管理层质量评估
6. ESG简要评估
7. 深度风险识别

要求：定性分析为主，数据支撑，客观中立，≤600字。"""

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=DeepResearchOutput,
                max_tokens=2500,
            )
            return {
                "deep_research": self._format_research_text(result),
                "deep_research_structured": result.model_dump(),
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "deep_research": analysis,
                "deep_research_structured": None,
                "status": "running",
            }

    @staticmethod
    def _summarize_shareholders(shareholders: list) -> str:
        """Summarize shareholder data."""
        lines = []
        for s in shareholders[:5]:
            name = s.get("holder_name", "")
            ratio = s.get("hold_ratio", "")
            ratio_str = f"({ratio:.2f}%)" if ratio else ""
            chg = s.get("chg_ratio", "")
            chg_str = f" 变动{chg:+.2f}%" if chg else ""
            lines.append(f"- {name} {ratio_str}{chg_str}")
        return "\n".join(lines) if lines else "暂无股东数据"

    @staticmethod
    def _summarize_reports(reports: list) -> str:
        """Summarize research reports."""
        lines = []
        for r in reports[:5]:
            organ = r.get("organ", "")
            rating = r.get("rating", "")
            target = r.get("target_price", "")
            target_str = f" 目标价{target}" if target else ""
            lines.append(f"- {organ}：评级{rating}{target_str}")
        return "\n".join(lines) if lines else "暂无研报数据"

    @staticmethod
    def _format_research_text(result: DeepResearchOutput) -> str:
        """Format structured research as readable text."""
        moat_lines = []
        for m in result.moat_analysis:
            strength_cn = {"strong": "强", "moderate": "中等", "weak": "弱", "none": "无"}.get(
                m.moat_strength, m.moat_strength
            )
            moat_lines.append(f"  • {m.moat_type}：{strength_cn} — {m.description}")

        drivers_text = "\n".join([f"  • {d}" for d in result.growth_drivers])
        risk_text = "\n".join([
            f"  • [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])

        moat_block = "\n".join(moat_lines)
        return f"""【护城河分析】
{moat_block}

【竞争格局】{result.competitive_landscape}

【产业链分析】{result.industry_chain}

【核心增长驱动】
{drivers_text}

【管理层质量】{result.management_quality}

【ESG评估】{result.esg_assessment}

【深度风险】
{risk_text}

【整体评级】{result.overall_rating} (置信度: {result.confidence_score:.0%})"""
