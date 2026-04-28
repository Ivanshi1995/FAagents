"""SEO (Seasoned Equity Offering / 定增) analysis agent."""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import SEOAnalysisOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class SEOAgent(BaseAgent):
    """定增深度分析Agent"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="seo_agent",
            role="定增分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行定增分析，返回结构化输出"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取公司基本面数据（定增是已上市公司的再融资）
        financial = data_manager.get_financial_data(stock_code)
        price_df = data_manager.get_daily_price(stock_code, days=30)

        # 获取SEO数据（当前Akshare无直接接口，使用空数据）
        seo_data = data_manager.get_seo_detail(stock_code)

        # 压缩数据
        if financial:
            financial = TextProcessor.compress_financial_data(financial)

        price_summary = None
        if price_df is not None and hasattr(price_df, 'to_dict'):
            price_summary = {
                "latest_close": float(price_df.iloc[-1]["收盘"]) if "收盘" in price_df.columns else None,
                "avg_30d": float(price_df["收盘"].mean()) if "收盘" in price_df.columns else None,
                "high_30d": float(price_df["最高"].max()) if "最高" in price_df.columns else None,
                "low_30d": float(price_df["最低"].min()) if "最低" in price_df.columns else None,
            }

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="定增分析师",
            task="基于公司基本面和股价数据完成定增分析",
            rules="1.定增目的与战略匹配度 2.底价测算与折扣率 3.摊薄影响测算 4.锁定期风险 5.整体投资建议",
            max_tokens=500,
        )

        user_prompt = self._build_prompt(stock_name, financial, price_summary, seo_data)

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=SEOAnalysisOutput,
                max_tokens=2000,
            )
            return {
                "seo_analysis": self._format_analysis_text(result),
                "seo_structured": result.model_dump(),
                "financial_data": financial,
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            # 降级到文本模式
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "seo_analysis": analysis,
                "seo_structured": None,
                "financial_data": financial,
                "status": "running",
            }

    def _build_prompt(
        self,
        stock_name: str,
        financial: Optional[Dict],
        price_summary: Optional[Dict],
        seo_data: Optional[Dict],
    ) -> str:
        """构建用户提示词"""
        financial_text = json.dumps(financial, ensure_ascii=False, indent=2) if financial else "暂无财务数据"
        price_text = json.dumps(price_summary, ensure_ascii=False, indent=2) if price_summary else "暂无股价数据"
        seo_text = json.dumps(seo_data, ensure_ascii=False, indent=2) if seo_data else "暂无定增方案数据（基于公开信息进行推演分析）"

        return f"""股票：{stock_name}

财务数据（单位：亿元）：
{financial_text}

近期股价概况：
{price_text}

定增方案数据：
{seo_text}

请完成定增深度分析，输出：
1. 定增目的评估：募资用途合理性、与公司战略匹配度
2. 底价测算分析：发行底价 vs 市价折扣率、历史定增折扣对比
3. 摊薄影响测算：EPS摊薄、BPS变化、ROE影响
4. 锁定期风险评估：大股东/机构认购比例、解禁抛压评估
5. 核心风险点（2-5条）

要求：数据驱动，客观中立，≤500字。"""

    @staticmethod
    def _format_analysis_text(result: SEOAnalysisOutput) -> str:
        """将结构化结果格式化为可读文本"""
        risk_text = "\n".join([
            f"- [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])
        return f"""【定增目的】{result.purpose_evaluation}

【底价测算】{result.price_analysis}

【摊薄影响】{result.dilution_impact}

【锁定期风险】{result.lockup_risk}

【风险因素】
{risk_text}

【整体评级】{result.overall_rating} (置信度: {result.confidence_score:.0%})"""
