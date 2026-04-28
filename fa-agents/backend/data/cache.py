import json
import redis
from typing import Optional, Any, Dict, Tuple
from datetime import datetime, timedelta

from core.config import settings


class CacheManager:
    """Redis缓存管理 with metadata envelope support."""

    def __init__(self):
        self.client = redis.from_url(settings.redis_url, decode_responses=True)

    def get(self, key: str) -> Optional[Any]:
        """获取缓存（向后兼容，不返回元数据）"""
        value = self.client.get(key)
        if value:
            try:
                parsed = json.loads(value)
                # 如果是元数据信封，解包返回 data
                if isinstance(parsed, dict) and "__meta" in parsed and "data" in parsed:
                    return parsed["data"]
                return parsed
            except json.JSONDecodeError:
                return value
        return None

    def set(self, key: str, value: Any, expire: int = 3600):
        """设置缓存（向后兼容）"""
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False, default=str)
        self.client.setex(key, timedelta(seconds=expire), value)

    def get_with_meta(self, key: str) -> Tuple[Optional[Any], Optional[Dict[str, Any]]]:
        """获取缓存及元数据.

        Returns:
            (data, meta) 元组。缓存不存在时返回 (None, None)。
        """
        value = self.client.get(key)
        if not value:
            return None, None

        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return value, None

        if isinstance(parsed, dict) and "__meta" in parsed and "data" in parsed:
            return parsed["data"], parsed["__meta"]

        # 非信封格式，直接返回数据
        return parsed, None

    def set_with_meta(
        self,
        key: str,
        data: Any,
        source: str,
        expire: int = 3600,
        extra_meta: Optional[Dict[str, Any]] = None,
    ):
        """设置缓存并附加元数据.

        Args:
            key: 缓存键
            data: 实际数据
            source: 数据来源标识 (如 'akshare', 'tushare')
            expire: TTL (秒)
            extra_meta: 额外元数据字段
        """
        meta = {
            "cached_at": datetime.now().isoformat(),
            "source": source,
            "ttl": expire,
        }
        if extra_meta:
            meta.update(extra_meta)

        envelope = {
            "__meta": meta,
            "data": data,
        }

        self.client.setex(
            key,
            timedelta(seconds=expire),
            json.dumps(envelope, ensure_ascii=False, default=str),
        )

    def delete(self, key: str):
        """删除缓存"""
        self.client.delete(key)

    # Typed helpers (legacy, use DataManager for new code)
    def get_financial_data(self, stock_code: str) -> Optional[dict]:
        return self.get(f"financial:{stock_code}")

    def set_financial_data(self, stock_code: str, data: dict):
        self.set(f"financial:{stock_code}", data, expire=86400)

    def get_price_data(self, stock_code: str) -> Optional[dict]:
        return self.get(f"price:{stock_code}")

    def set_price_data(self, stock_code: str, data: dict):
        self.set(f"price:{stock_code}", data, expire=3600)

    def get_news_data(self, stock_code: str) -> Optional[list]:
        return self.get(f"news:{stock_code}")

    def set_news_data(self, stock_code: str, data: list):
        self.set(f"news:{stock_code}", data, expire=7200)


cache = CacheManager()
