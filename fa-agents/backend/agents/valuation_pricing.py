"""Valuation pricing agent with absolute valuation models.

Extends relative valuation (peer comparison) with absolute valuation methods:
- DCF (Discounted Cash Flow)
- DDM (Dividend Discount Model) for dividend-paying stocks
- Industry-appropriate multiples

Outputs target price range and safety margin assessment.
"""

from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import ValuationPricingOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class ValuationPricingAgent(BaseAgent):
    """估值定价Agent：绝对估值 + 相对估值综合定价"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="valuation_pricing_agent",
            role="估值定价分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行估值定价分析"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取数据
        financial = data_manager.get_financial_data(stock_code)
        valuation_linkage = state.get("valuation_linkage_structured")
        earnings_forecast = state.get("earnings_forecast_structured")

        if not financial:
            return {
                "valuation_pricing": "[财务数据不足，无法完成估值定价]",
                "valuation_pricing_structured": None,
                "target_price": None,
                "status": "running",
            }

        financial = TextProcessor.compress_financial_data(financial)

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

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="估值定价分析师",
            task="基于财务数据和盈利预测，完成绝对估值与相对估值综合定价",
            rules="1.多方法交叉验证 2.明确假设与参数 3.给出目标价区间 4.评估安全边际",
            max_tokens=600,
        )

        # 准备估值联动数据文本
        linkage_text = "暂无估值联动数据"
        if valuation_linkage:
            linkage_text = json.dumps(
                {
                    "industry_overview": valuation_linkage.get("industry_overview", ""),
                    "target_valuation": valuation_linkage.get("target_valuation", ""),
                    "overall_rating": valuation_linkage.get("overall_rating", ""),
                },
                ensure_ascii=False,
                indent=2,
            )

        # 准备盈利预测数据文本
        forecast_text = "暂无盈利预测"
        if earnings_forecast:
            forecast_text = json.dumps(
                {
                    "forecast_years": [
                        {
                            "year": f.get("year"),
                            "revenue": f.get("revenue"),
                            "net_profit": f.get("net_profit"),
                            "eps": f.get("eps"),
                        }
                        for f in earnings_forecast.get("forecast_years", [])
                    ],
                    "key_assumptions": earnings_forecast.get("key_assumptions", []),
                },
                ensure_ascii=False,
                indent=2,
            )

        user_prompt = f"""股票：{stock_name} ({stock_code})
当前股价：{current_price if current_price else "暂无"}

【财务数据】
{json.dumps(financial, ensure_ascii=False, indent=2)}

【估值联动分析】
{linkage_text}

【盈利预测】
{forecast_text}

请完成估值定价分析：
1. DCF估值：基于自由现金流折现，给出合理价值区间
2. 相对估值：基于PE/PB/PS等行业倍数，给出合理价值区间
3. 若适用，DDM股利折现估值
4. 综合目标价区间及安全边际评估
5. 当前价格 vs 合理价值：高估/低估/合理判断
6. 核心假设与风险

要求：数据驱动，逻辑自洽，≤600字。"""

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=ValuationPricingOutput,
                max_tokens=2500,
            )
            return {
                "valuation_pricing": self._format_valuation_text(result),
                "valuation_pricing_structured": result.model_dump(),
                "target_price": result.target_price,
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1500)
            return {
                "valuation_pricing": analysis,
                "valuation_pricing_structured": None,
                "target_price": None,
                "status": "running",
            }

    @staticmethod
    def _format_valuation_text(result: ValuationPricingOutput) -> str:
        """Format structured valuation as readable text."""
        methods_text = "\n\n".join([
            f"【{m.method_name}】\n"
            f"  合理区间：{m.fair_value_low:.2f} - {m.fair_value_high:.2f}\n"
            f"  当前估值：{m.current_value:.2f}\n"
            f"  判断：{m.upside_downside}\n"
            f"  核心假设：{m.key_assumptions}"
            for m in result.valuation_methods
        ])

        risk_text = "\n".join([
            f"  • [{r.severity.upper()}] {r.description}"
            for r in result.risk_factors
        ])

        return f"""【多方法估值结果】

{methods_text}

【综合定价】
目标价：{result.target_price:.2f}元
目标区间：{result.target_price_low:.2f} - {result.target_price_high:.2f}元
安全边际：{result.safety_margin}

【估值结论】{result.valuation_conclusion}

【估值假设风险】
{risk_text}

【置信度】{result.confidence_score:.0%}"""
