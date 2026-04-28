from typing import Any, Dict, Optional
import json

from agents.base import BaseAgent
from agents.schemas import SentimentAnalysisOutput
from data.data_manager import data_manager
from utils.text_processor import TextProcessor


class SentimentAgent(BaseAgent):
    """市场舆情&情绪Agent"""

    def __init__(self, tracker=None, llm_provider: Optional[str] = None):
        super().__init__(
            name="sentiment_agent",
            role="市场情绪分析师",
            tracker=tracker,
            llm_provider=llm_provider,
        )

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行舆情分析，返回结构化输出"""
        stock_code = state["stock_code"]
        stock_name = state.get("stock_name", stock_code)

        # 获取数据
        news = data_manager.get_news(stock_code, limit=8)
        sentiment = data_manager.get_market_sentiment()

        if not news:
            return {
                "sentiment_analysis": "[新闻数据获取失败]",
                "status": "running",
                "sentiment_structured": None,
            }

        # 清洗新闻
        cleaned_news = []
        for item in news[:5]:  # 只取前5条
            cleaned = {
                "title": TextProcessor.clean_text(item.get("title", "")),
                "datetime": item.get("datetime", ""),
            }
            cleaned_news.append(cleaned)

        # 构建提示词
        system_prompt = TextProcessor.format_prompt(
            role="市场情绪分析师",
            task="基于新闻舆情分析市场情绪",
            rules="1.新闻摘要 2.情绪打分(-5~+5) 3.关键事件 4.风险提示",
            max_tokens=400,
        )

        user_prompt = self._build_prompt(stock_name, cleaned_news, sentiment)

        # 调用结构化LLM
        try:
            result = self._call_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                output_schema=SentimentAnalysisOutput,
                max_tokens=2000,
            )
            return {
                "sentiment_analysis": self._format_analysis_text(result),
                "sentiment_structured": result.model_dump(),
                "news_data": cleaned_news,
                "market_sentiment": sentiment,
                "status": "running",
            }
        except Exception as e:
            self.logger.error(f"结构化输出失败，降级到文本模式: {e}")
            # 降级到文本模式
            analysis = self._call_llm(system_prompt, user_prompt, max_tokens=1200)
            return {
                "sentiment_analysis": analysis,
                "sentiment_structured": None,
                "news_data": cleaned_news,
                "market_sentiment": sentiment,
                "status": "running",
            }

    def _build_prompt(self, stock_name: str, news: list, sentiment: Dict) -> str:
        """构建用户提示词"""
        market_info = ""
        if sentiment:
            market_info = f"\n市场整体情绪：涨停{sentiment.get('zt_count', 0)}家，跌停{sentiment.get('dt_count', 0)}家"

        return f"""股票：{stock_name}

近期新闻（按时间倒序）：
{json.dumps(news, ensure_ascii=False, indent=2)}
{market_info}

请完成舆情分析，输出：
1. 新闻要点摘要（3-5条）
2. 市场情绪打分（-5到+5，0为中性）
3. 关键催化事件
4. 潜在风险信号

要求：客观中立，≤400字。"""

    @staticmethod
    def _format_analysis_text(result: SentimentAnalysisOutput) -> str:
        """将结构化结果格式化为可读文本"""
        news_summary = "\n".join([
            f"- {n.title} (情绪: {n.sentiment_score:+d})"
            for n in result.news_summary
        ])
        return f"""【新闻摘要】
{news_summary}

【整体情绪】{result.overall_sentiment_score:+d} ({result.market_mood})

【关键催化】{', '.join(result.key_catalysts)}

【风险信号】{', '.join(result.risk_signals)}

【置信度】{result.confidence_score:.0%}"""
