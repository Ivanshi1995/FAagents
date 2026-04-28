import tiktoken
from typing import Optional
import time


class TokenTracker:
    """Token消耗追踪器"""

    def __init__(self, max_tokens: int = 8000):
        self.max_tokens = max_tokens
        self.total_input = 0
        self.total_output = 0
        self.call_count = 0
        self.start_time = time.time()

        # 使用cl100k_base编码器（适配大多数模型）
        try:
            self.encoder = tiktoken.get_encoding("cl100k_base")
        except Exception:
            self.encoder = None

    def count_tokens(self, text: str) -> int:
        """计算文本Token数"""
        if not text:
            return 0
        if self.encoder:
            return len(self.encoder.encode(text))
        # 降级：中文字符按1.5Token估算
        return int(len(text) * 0.6)

    def record_tokens(self, input_tokens: int = 0, output_tokens: int = 0):
        """按给定Token数记录消耗"""
        self.total_input += input_tokens
        self.total_output += output_tokens
        self.call_count += 1

    def record_call(self, input_text: str, output_text: str):
        """记录一次LLM调用的Token消耗"""
        input_tokens = self.count_tokens(input_text)
        output_tokens = self.count_tokens(output_text)
        self.total_input += input_tokens
        self.total_output += output_tokens
        self.call_count += 1

    def check_budget(self) -> bool:
        """检查是否超出Token预算"""
        return self.total_input + self.total_output < self.max_tokens

    @property
    def total_tokens(self) -> int:
        return self.total_input + self.total_output

    def get_summary(self) -> dict:
        """获取Token消耗摘要"""
        elapsed = time.time() - self.start_time
        return {
            "total_tokens": self.total_tokens,
            "input_tokens": self.total_input,
            "output_tokens": self.total_output,
            "call_count": self.call_count,
            "avg_tokens_per_call": round(self.total_tokens / max(self.call_count, 1), 1),
            "elapsed_seconds": round(elapsed, 2),
            "tokens_per_second": round(self.total_tokens / max(elapsed, 0.1), 1),
            "budget_used_pct": round(self.total_tokens / self.max_tokens * 100, 1),
        }
