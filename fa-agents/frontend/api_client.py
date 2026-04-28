"""HTTP client for the FA Agents backend API."""

import os
from typing import Optional

import requests

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")


def create_research_task(stock_code: str, stock_name: Optional[str] = None, task_type: str = "stock") -> dict:
    """Create a new research task (stock/IPO/SEO)."""
    payload = {"stock_code": stock_code}
    if stock_name:
        payload["stock_name"] = stock_name

    endpoint_map = {
        "stock": "/research/stock",
        "ipo": "/research/ipo",
        "seo": "/research/seo",
    }
    endpoint = endpoint_map.get(task_type, "/research/stock")
    resp = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_task_status(task_id: str) -> dict:
    """Get task status."""
    resp = requests.get(f"{API_BASE}/research/status/{task_id}", timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_task_result(task_id: str) -> dict:
    """Get full research result including report."""
    resp = requests.get(f"{API_BASE}/research/result/{task_id}", timeout=10)
    resp.raise_for_status()
    return resp.json()


def list_tasks(limit: int = 20, offset: int = 0) -> dict:
    """List research tasks."""
    resp = requests.get(
        f"{API_BASE}/tasks", params={"limit": limit, "offset": offset}, timeout=10
    )
    resp.raise_for_status()
    return resp.json()


def list_reports(limit: int = 20, offset: int = 0) -> dict:
    """List generated reports."""
    resp = requests.get(
        f"{API_BASE}/reports", params={"limit": limit, "offset": offset}, timeout=10
    )
    resp.raise_for_status()
    return resp.json()


def download_task_report(task_id: str) -> bytes:
    """Download report for a task (PDF or HTML fallback)."""
    resp = requests.get(
        f"{API_BASE}/research/download/{task_id}", timeout=30
    )
    resp.raise_for_status()
    return resp.content
