"""Valuation linkage analysis agent.

Compares target stock valuation against peer companies in the same industry,
providing cross-market pricing insights for stock/IPO/SEO research.
"""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import ValuationLinkageOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class ValuationLinkageAgent(BaseAgent):
    """估值联动分析Agent：一二级市场估值对标"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="valuation_linkage_agent",
            role="估值分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行估值联动分析，返回结构化输出"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)
        task_type = state.get("task_type", "stock_research")

        # 获取估值联动数据
        linkage_data = data_manager.get_valuation_linkage(stock_code)
        if not linkage_data:
            return {
                "valuation_linkage": "[估值联动数据获取失败]",
                "status": "running",
                "valuation_linkage_structured": None,
            }

        target = linkage_data.get("target", {})
        peers = linkage_data.get("peers", [])
        summary = linkage_data.get("metrics_summary", {})

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="估值分析师",
            task="基于同行业可比公司估值数据，完成一二级市场估值联动分析",
            rules="1.客观对标 2.数据驱动 3.区分一级/二级市场差异 4.标注不确定性",
            max_tokens=600,
        )

        user_prompt = self._build_prompt(
            stock_name, task_type, target, peers, summary, linkage_data
        )

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=ValuationLinkageOutput,
                max_tokens=2500,
            )
            return {
                "valuation_linkage": self._format_analysis_text(result),
                "valuation_linkage_structured": result.model_dump(),
                "peer_data": linkage_data,
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "valuation_linkage": analysis,
                "valuation_linkage_structured": None,
                "peer_data": linkage_data,
                "status": "running",
            }

    def _build_prompt(
        self,
        stock_name: str,
        task_type: str,
        target: Dict,
        peers: list,
        summary: Dict,
        linkage_data: Dict,
    ) -> str:
        """构建用户提示词"""
        industry = linkage_data.get("industry", "未知")
        sub_industry = linkage_data.get("sub_industry", "未知")

        target_text = json.dumps(target, ensure_ascii=False, indent=2) if target else "暂无标的估值数据"
        peers_text = json.dumps(peers, ensure_ascii=False, indent=2) if peers else "暂无可比公司数据"
        summary_text = json.dumps(summary, ensure_ascii=False, indent=2) if summary else "暂无统计摘要"

        task_context = ""
        if task_type == "ipo_research":
            task_context = "\n【任务类型】IPO投研 — 请重点评估发行定价相对于二级行业均价的合理性，分析破发风险。"
        elif task_type == "seo_research":
            task_context = "\n【任务类型】定增投研 — 请重点评估定增底价折扣相对于行业历史水平的合理性，分析摊薄风险。"
        else:
            task_context = "\n【任务类型】二级市场个股投研 — 请重点评估当前估值在行业中的相对位置，判断高估/低估。"

        return f"""股票：{stock_name}
所属行业：{industry} / {sub_industry}
{task_context}

【标的估值数据】
{target_text}

【可比公司估值数据】
{peers_text}

【行业估值统计摘要】
{summary_text}

请完成估值联动分析，输出：
1. 行业估值概览：当前行业整体估值水平、历史分位判断
2. 同行对标分析：与可比公司在PE/PB/增速维度的具体对比
3. 标的估值定位：当前估值在行业中的相对位置、合理性判断
4. 定价评估：若适用，评估IPO/定增定价的合理性
5. 核心风险点（2-5条）

要求：数据驱动，客观中立，≤600字。"""

    @staticmethod
    def _format_analysis_text(result: ValuationLinkageOutput) -> str:
        """将结构化结果格式化为可读文本"""
        risk_text = "\n".join([
            f"- [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])

        peers_text = ""
        if result.key_peers:
            peers_lines = [
                f"  • {p.stock_name} ({p.stock_code}): PE={p.pe_ttm}, PB={p.pb}, 市值={p.market_cap}亿, 位置={p.relative_position}"
                for p in result.key_peers
            ]
            peers_text = "\n".join(peers_lines)
        else:
            peers_text = "  • 暂无可比公司数据"

        return f"""【行业估值概览】{result.industry_overview}

【同行对标】{result.peer_comparison}

【可比公司明细】
{peers_text}

【标的估值定位】{result.target_valuation}

【IPO定价评估】{result.ipo_pricing_assessment}

【定增定价评估】{result.seo_pricing_assessment}

【风险因素】
{risk_text}

【整体评级】{result.overall_rating} (置信度: {result.confidence_score:.0%})"""
