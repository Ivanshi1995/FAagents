#!/usr/bin/env python3
"""
日度投研任务触发脚本
用法: python daily_task.py
"""
import asyncio
import httpx
from datetime import datetime

from core.config import settings


API_BASE = "http://localhost:8000"


async def run_daily_research():
    """执行自选池日度投研"""
    watchlist = settings.watchlist_list
    print(f"[{datetime.now()}] 开始日度投研，自选池: {watchlist}")

    async with httpx.AsyncClient() as client:
        for stock_code in watchlist:
            try:
                resp = await client.post(
                    f"{API_BASE}/research/stock",
                    json={"stock_code": stock_code},
                    timeout=300,
                )
                result = resp.json()
                print(f"  {stock_code}: {result.get('status')} - {result.get('message')}")
            except Exception as e:
                print(f"  {stock_code}: 失败 - {e}")

    print(f"[{datetime.now()}] 日度投研完成")


if __name__ == "__main__":
    asyncio.run(run_daily_research())
