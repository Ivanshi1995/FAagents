from typing import Dict, Any, Optional
from datetime import datetime

from core.logging import get_logger
from report.charts import generate_all_charts, embed_chart_in_markdown

logger = get_logger(__name__)


class ReportGenerator:
    """Generate research reports from agent outputs.

    Uses structured data when available for enhanced formatting,
    falls back to text fields for backward compatibility.
    """

    def generate(self, state: Dict[str, Any]) -> str:
        """Generate markdown report from state."""
        stock_code = state.get("stock_code", "Unknown")
        stock_name = state.get("stock_name", stock_code)
        task_id = state.get("task_id", "")
        task_type = state.get("task_type", "stock_research")

        if stock_name and stock_name != stock_code:
            stock_display = f"{stock_name} ({stock_code})"
        else:
            stock_display = stock_code

        # 生成图表（仅当价格/财务数据可用时）
        charts_section = self._generate_charts_section(state)

        # 估值联动章节（所有类型都包含）
        valuation_section = self._generate_valuation_linkage_section(state)

        # 根据任务类型选择报告结构
        if task_type == "ipo_research":
            sections = [
                self._generate_header(stock_display, task_id, report_type="IPO投研"),
                self._generate_investment_recommendation_section(state),
                self._generate_ipo_section(state),
                charts_section,
                valuation_section,
                self._generate_earnings_forecast_section(state),
                self._generate_valuation_pricing_section(state),
                self._generate_deep_research_section(state),
                self._generate_strategist_section(state),
                self._generate_disclaimer(),
                self._generate_footer(state),
            ]
        elif task_type == "seo_research":
            sections = [
                self._generate_header(stock_display, task_id, report_type="定增投研"),
                self._generate_investment_recommendation_section(state),
                self._generate_seo_section(state),
                charts_section,
                valuation_section,
                self._generate_earnings_forecast_section(state),
                self._generate_valuation_pricing_section(state),
                self._generate_deep_research_section(state),
                self._generate_strategist_section(state),
                self._generate_disclaimer(),
                self._generate_footer(state),
            ]
        else:
            # 默认：二级市场个股投研（Phase 10 增强版）
            sections = [
                self._generate_header(stock_display, task_id, report_type="个股投研"),
                self._generate_investment_recommendation_section(state),
                self._generate_fundamental_section(state),
                self._generate_earnings_forecast_section(state),
                charts_section,
                self._generate_sentiment_section(state),
                valuation_section,
                self._generate_valuation_pricing_section(state),
                self._generate_deep_research_section(state),
                self._generate_strategist_section(state),
                self._generate_disclaimer(),
                self._generate_footer(state),
            ]

        report = "\n\n---\n\n".join(sections)
        logger.debug(f"Report generated for {stock_code}, type={task_type}, structured={self._has_structured(state)}")
        return report

    def _has_structured(self, state: Dict[str, Any]) -> bool:
        return any([
            state.get("fundamental_structured"),
            state.get("sentiment_structured"),
            state.get("strategist_structured"),
            state.get("ipo_structured"),
            state.get("seo_structured"),
            state.get("valuation_linkage_structured"),
        ])

    def _generate_valuation_linkage_section(self, state: Dict[str, Any]) -> str:
        """Generate valuation linkage (peer comparison) section."""
        structured = state.get("valuation_linkage_structured")

        if structured:
            rating = structured.get("overall_rating", "neutral")
            rating_cn = {"bullish": "看多", "neutral": "中性", "bearish": "看空"}.get(rating, "中性")
            confidence = structured.get("confidence_score", 0)

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            peers = structured.get("key_peers", [])
            peers_text = "\n".join([
                f"| {p.get('stock_name', '')} | {p.get('pe_ttm', 'N/A')} | {p.get('pb', 'N/A')} | {p.get('market_cap', 'N/A')}亿 | {p.get('relative_position', 'N/A')} |"
                for p in peers
            ]) if peers else "| 暂无数据 | - | - | - | - |"

            return f"""## 估值联动分析

**整体评级**: {rating_cn}{f" (置信度: {confidence:.0%})" if confidence > 0 else ""}

### 行业估值概览
{structured.get("industry_overview", "暂无数据")}

### 同行对标分析
{structured.get("peer_comparison", "暂无数据")}

### 可比公司估值对比
| 公司 | PE-TTM | PB | 市值 | 相对位置 |
|------|--------|-----|------|----------|
{peers_text}

### 标的估值定位
{structured.get("target_valuation", "暂无数据")}

### IPO定价评估
{structured.get("ipo_pricing_assessment", "暂无数据")}

### 定增定价评估
{structured.get("seo_pricing_assessment", "暂无数据")}

### 风险因素
{risks_text}"""

        # Fallback to text
        analysis = state.get("valuation_linkage", "[数据不可用]")
        if not analysis or analysis == "[数据不可用]":
            return ""
        return f"""## 估值联动分析

{analysis}"""

    def _generate_charts_section(self, state: Dict[str, Any]) -> str:
        """Generate chart section with embedded images."""
        stock_code = state.get("stock_code", "")
        price_df = state.get("price_data")
        financial_data = state.get("financial_data")
        peer_data = state.get("peer_data")

        # price_data may be stored as list/dict from graph state serialization
        if price_df is not None and hasattr(price_df, "empty"):
            pass  # Already a DataFrame
        elif isinstance(price_df, list) and price_df:
            import pandas as pd
            price_df = pd.DataFrame(price_df)
        elif isinstance(price_df, dict):
            import pandas as pd
            price_df = pd.DataFrame([price_df])
        else:
            price_df = None

        charts = generate_all_charts(stock_code, price_df, financial_data, peer_data)

        parts = ["## 数据可视化"]

        if charts.get("price_trend"):
            parts.append("\n### 价格走势")
            parts.append(embed_chart_in_markdown(charts["price_trend"], "price_trend"))

        if charts.get("kline"):
            parts.append("\n### K线图")
            parts.append(embed_chart_in_markdown(charts["kline"], "kline"))

        if charts.get("financial_radar"):
            parts.append("\n### 财务指标雷达")
            parts.append(embed_chart_in_markdown(charts["financial_radar"], "financial_radar"))

        if charts.get("peer_valuation"):
            parts.append("\n### 估值联动对比")
            parts.append(embed_chart_in_markdown(charts["peer_valuation"], "peer_valuation"))

        if len(parts) == 1:
            # No charts generated
            return ""

        return "\n".join(parts)

    def _generate_header(self, stock_display: str, task_id: str, report_type: str = "个股投研") -> str:
        """Generate report header."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        return f"""# 投研分析报告

> **标的**：{stock_display}
> **报告类型**：{report_type}
> **生成时间**：{timestamp}
> **任务ID**：{task_id}"""

    def _generate_conclusion_section(self, state: Dict[str, Any]) -> str:
        """Generate core conclusion section."""
        structured = state.get("strategist_structured")

        if structured:
            conclusion = structured.get("final_conclusion", "暂无结论")
            risk_level = structured.get("risk_level", "中")
            confidence = structured.get("confidence_score", 0)
        else:
            conclusion = state.get("final_conclusion", "[数据不可用]")
            risk_level = state.get("risk_level", "中")
            confidence = 0

        risk_emoji = {"低": "🟢", "中": "🟡", "高": "🔴"}.get(risk_level, "🟡")

        confidence_text = f" (置信度: {confidence:.0%})" if confidence > 0 else ""

        return f"""## 一、核心结论

{conclusion}

**风险评级**：{risk_emoji} {risk_level}风险{confidence_text}"""

    def _generate_fundamental_section(self, state: Dict[str, Any]) -> str:
        """Generate fundamental analysis section."""
        structured = state.get("fundamental_structured")

        if structured:
            rating = structured.get("overall_rating", "neutral")
            rating_cn = {"bullish": "看多", "neutral": "中性", "bearish": "看空"}.get(rating, "中性")
            confidence = structured.get("confidence_score", 0)

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            return f"""## 二、基本面分析

**整体评级**: {rating_cn}{f" (置信度: {confidence:.0%})" if confidence > 0 else ""}

### 营收分析
{structured.get("revenue_analysis", "暂无数据")}

### 盈利质量
{structured.get("profit_quality", "暂无数据")}

### 估值评估
{structured.get("valuation_assessment", "暂无数据")}

### 风险因素
{risks_text}"""

        # Fallback to text
        analysis = state.get("fundamental_analysis", "[数据不可用]")
        return f"""## 二、基本面分析

{analysis}"""

    def _generate_seo_section(self, state: Dict[str, Any]) -> str:
        """Generate SEO (定增) analysis section."""
        structured = state.get("seo_structured")

        if structured:
            rating = structured.get("overall_rating", "neutral")
            rating_cn = {"bullish": "看多", "neutral": "中性", "bearish": "看空"}.get(rating, "中性")
            confidence = structured.get("confidence_score", 0)

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            return f"""## 二、定增深度分析

**整体评级**: {rating_cn}{f" (置信度: {confidence:.0%})" if confidence > 0 else ""}

### 定增目的评估
{structured.get("purpose_evaluation", "暂无数据")}

### 底价测算分析
{structured.get("price_analysis", "暂无数据")}

### 摊薄影响测算
{structured.get("dilution_impact", "暂无数据")}

### 锁定期风险评估
{structured.get("lockup_risk", "暂无数据")}

### 风险因素
{risks_text}"""

        # Fallback to text
        analysis = state.get("seo_analysis", "[数据不可用]")
        return f"""## 二、定增深度分析

{analysis}"""

    def _generate_ipo_section(self, state: Dict[str, Any]) -> str:
        """Generate IPO analysis section."""
        structured = state.get("ipo_structured")

        if structured:
            rating = structured.get("overall_rating", "neutral")
            rating_cn = {"bullish": "看多", "neutral": "中性", "bearish": "看空"}.get(rating, "中性")
            confidence = structured.get("confidence_score", 0)

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            return f"""## 二、IPO深度分析

**整体评级**: {rating_cn}{f" (置信度: {confidence:.0%})" if confidence > 0 else ""}

### 行业定位
{structured.get("industry_position", "暂无数据")}

### 募投项目评估
{structured.get("fundraising_evaluation", "暂无数据")}

### 财务合规
{structured.get("financial_compliance", "暂无数据")}

### 发行估值
{structured.get("valuation_assessment", "暂无数据")}

### 上市前景
{structured.get("listing_prospect", "暂无数据")}

### 风险因素
{risks_text}"""

        # Fallback to text
        analysis = state.get("ipo_analysis", "[数据不可用]")
        return f"""## 二、IPO深度分析

{analysis}"""

    def _generate_sentiment_section(self, state: Dict[str, Any]) -> str:
        """Generate sentiment analysis section."""
        structured = state.get("sentiment_structured")

        if structured:
            score = structured.get("overall_sentiment_score", 0)
            mood = structured.get("market_mood", "neutral")
            mood_cn = {"optimistic": "乐观", "neutral": "中性", "pessimistic": "悲观"}.get(mood, "中性")
            confidence = structured.get("confidence_score", 0)

            news = structured.get("news_summary", [])
            news_text = "\n".join([
                f"- {n.get('title', '')} (情绪: {n.get('sentiment_score', 0):+d})"
                for n in news[:3]
            ]) if news else "- 暂无关键新闻"

            catalysts = structured.get("key_catalysts", [])
            risks = structured.get("risk_signals", [])
            catalysts_text = "\n".join(['- ' + c for c in catalysts]) if catalysts else "- 暂无"
            risks_text = "\n".join(['- ' + r for r in risks]) if risks else "- 暂无"
            confidence_text = f", 置信度: {confidence:.0%}" if confidence > 0 else ""

            return f"""## 四、舆情情绪分析

**市场情绪**: {mood_cn} (得分: {score:+d}/+5{confidence_text})

### 关键新闻
{news_text}

### 催化事件
{catalysts_text}

### 风险信号
{risks_text}"""

        # Fallback to text
        analysis = state.get("sentiment_analysis", "[数据不可用]")
        return f"""## 三、舆情情绪分析

{analysis}"""

    def _generate_strategist_section(self, state: Dict[str, Any]) -> str:
        """Generate strategist conclusion section."""
        structured = state.get("strategist_structured")

        if structured:
            bull = structured.get("bull_view", {})
            bear = structured.get("bear_view", {})
            neutral = structured.get("neutral_view", {})
            confidence = structured.get("confidence_score", 0)

            def format_view(view: dict) -> str:
                thesis = view.get("thesis", "")
                args = view.get("key_arguments", [])
                conf = view.get("confidence", "medium")
                conf_cn = {"high": "高", "medium": "中", "low": "低"}.get(conf, "中")
                args_text = "\n".join([f"  - {a}" for a in args]) if args else "  - 暂无"
                return f"""{thesis}
置信度: {conf_cn}
论据:
{args_text}"""

            assumptions = structured.get("key_assumptions", [])
            assumptions_text = "\n".join(['- ' + a for a in assumptions]) if assumptions else "- 暂无"

            return f"""## 七、多立场观点

### 看多观点
{format_view(bull)}

### 看空观点
{format_view(bear)}

### 中性观点
{format_view(neutral)}

**综合置信度**: {confidence:.0%}

**关键假设**: {assumptions_text}"""

        # Fallback to text fields
        bull = state.get("bull_view", "[数据不可用]")
        bear = state.get("bear_view", "[数据不可用]")
        neutral = state.get("neutral_view", "[数据不可用]")

        return f"""## 七、多立场观点

### 看多观点
{bull}

### 看空观点
{bear}

### 中性观点
{neutral}"""

    def _generate_earnings_forecast_section(self, state: Dict[str, Any]) -> str:
        """Generate earnings forecast section."""
        structured = state.get("earnings_forecast_structured")

        if structured:
            forecast_years = structured.get("forecast_years", [])
            forecast_table = "| 年份 | 营收(亿) | 净利润(亿) | EPS | 营收增速 | 净利增速 |\n"
            forecast_table += "|------|----------|------------|-----|----------|----------|\n"
            for f in forecast_years:
                forecast_table += f"| {f.get('year', '')} | {f.get('revenue', 'N/A')} | {f.get('net_profit', 'N/A')} | {f.get('eps', 'N/A')} | {f.get('revenue_growth', 'N/A')}% | {f.get('profit_growth', 'N/A')}% |\n"

            assumptions = structured.get("key_assumptions", [])
            assumptions_text = "\n".join([f"- {a}" for a in assumptions]) if assumptions else "- 暂无"

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            confidence = structured.get("confidence_score", 0)

            return f"""## 三、盈利预测

{forecast_table}

**预测方法论**：{structured.get("forecast_method", "暂无")}

**一致预期对比**：{structured.get("consensus_comparison", "暂无")}

**预期差挖掘**：{structured.get("expectation_gap", "暂无")}

**核心假设**
{assumptions_text}

**预测风险**
{risks_text}

**置信度**：{confidence:.0%}"""

        # Fallback to text
        analysis = state.get("earnings_forecast", "")
        if not analysis:
            return ""
        return f"""## 三、盈利预测

{analysis}"""

    def _generate_valuation_pricing_section(self, state: Dict[str, Any]) -> str:
        """Generate valuation pricing section."""
        structured = state.get("valuation_pricing_structured")

        if structured:
            methods = structured.get("valuation_methods", [])
            methods_text = "\n\n".join([
                f"**{m.get('method_name', '')}**：合理区间 {m.get('fair_value_low', 'N/A')} - {m.get('fair_value_high', 'N/A')}，当前 {m.get('current_value', 'N/A')}，判断：{m.get('upside_downside', 'N/A')}\n"
                f"核心假设：{m.get('key_assumptions', '暂无')}"
                for m in methods
            ])

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            target = structured.get("target_price", 0)
            target_low = structured.get("target_price_low", 0)
            target_high = structured.get("target_price_high", 0)

            return f"""## 五、估值定价

**目标价**：{target:.2f}元
**目标区间**：{target_low:.2f} - {target_high:.2f}元
**安全边际**：{structured.get("safety_margin", "暂无")}

### 多方法估值结果
{methods_text}

### 估值综合结论
{structured.get("valuation_conclusion", "暂无")}

### 估值假设风险
{risks_text}

**置信度**：{structured.get('confidence_score', 0):.0%}"""

        # Fallback to text
        analysis = state.get("valuation_pricing", "")
        if not analysis:
            return ""
        return f"""## 五、估值定价

{analysis}"""

    def _generate_deep_research_section(self, state: Dict[str, Any]) -> str:
        """Generate deep research section."""
        structured = state.get("deep_research_structured")

        if structured:
            moats = structured.get("moat_analysis", [])
            moat_text = "\n".join([
                f"- **{m.get('moat_type', '')}**：{'强' if m.get('moat_strength') == 'strong' else '中等' if m.get('moat_strength') == 'moderate' else '弱' if m.get('moat_strength') == 'weak' else '无'} — {m.get('description', '')}"
                for m in moats
            ]) if moats else "- 暂无"

            drivers = structured.get("growth_drivers", [])
            drivers_text = "\n".join([f"- {d}" for d in drivers]) if drivers else "- 暂无"

            risks = structured.get("risk_factors", [])
            risks_text = "\n".join([
                f"- **[{r.get('severity', 'medium').upper()}]** {r.get('description', '')}"
                for r in risks
            ]) if risks else "- 暂无显著风险"

            rating = structured.get("overall_rating", "neutral")
            rating_cn = {"bullish": "看多", "neutral": "中性", "bearish": "看空"}.get(rating, "中性")
            confidence = structured.get("confidence_score", 0)

            return f"""## 六、深度研究

**整体评级**：{rating_cn}{f" (置信度: {confidence:.0%})" if confidence > 0 else ""}

### 护城河分析
{moat_text}

### 竞争格局
{structured.get("competitive_landscape", "暂无数据")}

### 产业链分析
{structured.get("industry_chain", "暂无数据")}

### 核心增长驱动
{drivers_text}

### 管理层质量
{structured.get("management_quality", "暂无数据")}

### ESG评估
{structured.get("esg_assessment", "暂无数据")}

### 深度风险识别
{risks_text}"""

        # Fallback to text
        analysis = state.get("deep_research", "")
        if not analysis:
            return ""
        return f"""## 六、深度研究

{analysis}"""

    def _generate_investment_recommendation_section(self, state: Dict[str, Any]) -> str:
        """Generate investment recommendation section."""
        structured = state.get("investment_recommendation_structured")

        if structured:
            rating = structured.get("rating", "neutral")
            rating_cn = structured.get("rating_cn", "中性")
            rating_emoji = {
                "strong_buy": "🔥",
                "buy": "🟢",
                "accumulate": "🟡",
                "neutral": "⚪",
                "reduce": "🟠",
                "sell": "🔴",
            }.get(rating, "⚪")

            target = structured.get("target_price", 0)
            target_range = structured.get("target_price_range", "")
            current = structured.get("current_price", 0)
            upside = structured.get("upside_potential", "")

            horizon = structured.get("investment_horizon", "medium_term")
            horizon_cn = {
                "short_term": "短期（1-3个月）",
                "medium_term": "中期（3-12个月）",
                "long_term": "长期（1年以上）",
            }.get(horizon, horizon)

            logic = structured.get("core_logic", [])
            logic_text = "\n".join([f"{i+1}. {l}" for i, l in enumerate(logic)])

            risks = structured.get("key_risks", [])
            risks_text = "\n".join([f"{i+1}. {r}" for i, r in enumerate(risks)])

            position = structured.get("position_suggestion", "")
            risk_level = structured.get("risk_level", "中")
            risk_emoji = {"低": "🟢", "中": "🟡", "高": "🔴"}.get(risk_level, "🟡")
            confidence = structured.get("confidence_score", 0)

            return f"""## 一、投资建议

### 评级与目标价

**投资评级**：{rating_emoji} {rating_cn}
**目标价**：{target:.2f}元
**目标区间**：{target_range}
**当前价格**：{current:.2f}元
**空间评估**：{upside}
**投资时间维度**：{horizon_cn}
**仓位建议**：{position}
**风险等级**：{risk_emoji} {risk_level}风险

### 核心投资逻辑
{logic_text}

### 关键风险
{risks_text}

**综合置信度**：{confidence:.0%}"""

        # Fallback: use strategist conclusion if no recommendation
        return self._generate_conclusion_section(state)

    def _generate_disclaimer(self) -> str:
        """Generate disclaimer section."""
        return """## 八、风险提示

1. 本报告由AI生成，仅供参考，不构成投资建议
2. 数据来源于公开信息，可能存在延迟或误差
3. 市场存在不可预测风险，请独立判断"""

    def _generate_footer(self, state: Dict[str, Any]) -> str:
        """Generate report footer with metadata."""
        token_summary = state.get("token_summary", {})

        return f"""## 九、技术信息

- Token消耗：{token_summary.get('total_tokens', 'N/A')}
- LLM调用次数：{token_summary.get('call_count', 'N/A')}
- 任务耗时：{token_summary.get('elapsed_seconds', 'N/A')}秒
- 结构化数据：{"是" if self._has_structured(state) else "否"}

---

*免责声明：本报告仅作为投研分析参考，不构成任何投资建议。投资者应独立判断，自负盈亏。*"""
