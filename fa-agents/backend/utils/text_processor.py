import re
from typing import Optional


class TextProcessor:
    """文本预处理工具：减少无效Token消耗"""

    @staticmethod
    def clean_text(text: str) -> str:
        """清洗文本：删除无效字符"""
        if not text:
            return ""
        # 删除多余空行
        text = re.sub(r'\n{3,}', '\n\n', text)
        # 删除重复空格
        text = re.sub(r' {2,}', ' ', text)
        # 删除页眉页脚常见模式
        text = re.sub(r'第\s*\d+\s*页\s*/\s*\d+\s*页', '', text)
        text = re.sub(r'Page\s*\d+\s*/\s*\d+', '', text)
        # 删除水印文字
        text = re.sub(r'www\.[a-zA-Z0-9.-]+\.(com|cn|net)', '', text)
        return text.strip()

    @staticmethod
    def compress_financial_data(data: dict) -> dict:
        """压缩财务数据：数值精度瘦身"""
        compressed = {}
        for key, value in data.items():
            if isinstance(value, float):
                # 金额保留2位小数，比率保留4位
                if '率' in key or 'ratio' in key.lower() or 'pct' in key.lower():
                    compressed[key] = round(value, 4)
                else:
                    compressed[key] = round(value, 2)
            elif isinstance(value, dict):
                compressed[key] = TextProcessor.compress_financial_data(value)
            else:
                compressed[key] = value
        return compressed

    @staticmethod
    def truncate_text(text: str, max_tokens: int = 2000) -> str:
        """按Token数截断文本"""
        if not text:
            return ""
        # 中文字符按1.5Token估算
        max_chars = int(max_tokens / 0.6)
        if len(text) <= max_chars:
            return text
        return text[:max_chars] + "\n...[内容已截断]"

    @staticmethod
    def format_prompt(role: str, task: str, rules: str, max_tokens: int = 100) -> str:
        """生成极简系统提示词"""
        return (
            f"【角色】{role}\n"
            f"【任务】{task}\n"
            f"【规则】{rules}\n"
            f"【约束】要点式输出，≤{max_tokens}字，客观中立，禁止编造数据"
        )
