"""Report chart generation module.

Generates visualization charts for research reports:
- Price trend line chart
- Financial metrics radar chart
- K-line candlestick chart (when OHLCV data available)

Charts are returned as base64-encoded PNG strings for inline embedding
in Markdown reports.
"""

import base64
import io
from typing import Dict, Any, Optional, List

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from core.logging import get_logger

logger = get_logger(__name__)

# Chinese font fallback — try common system fonts
CHINESE_FONTS = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Microsoft YaHei",
    "SimHei",
    "STHeiti",
    "Arial Unicode MS",
    "DejaVu Sans",
]

_cached_chinese_font: Optional[str] = None


def _setup_chinese_font():
    """Configure matplotlib to use a Chinese-capable font."""
    global _cached_chinese_font
    if _cached_chinese_font is not None:
        plt.rcParams["font.sans-serif"] = [_cached_chinese_font] + plt.rcParams.get("font.sans-serif", [])
        plt.rcParams["axes.unicode_minus"] = False
        return _cached_chinese_font

    import matplotlib.font_manager as fm

    available = {f.name for f in fm.fontManager.ttflist}
    for font in CHINESE_FONTS:
        if font in available:
            _cached_chinese_font = font
            plt.rcParams["font.sans-serif"] = [font] + plt.rcParams.get("font.sans-serif", [])
            plt.rcParams["axes.unicode_minus"] = False
            return font

    # Last resort: search for any font with CJK / Chinese / GB in name
    for f in fm.fontManager.ttflist:
        name = f.name.lower()
        if any(k in name for k in ("cjk", "chinese", "noto sans sc", "noto sans cjk", "source han")):
            _cached_chinese_font = f.name
            plt.rcParams["font.sans-serif"] = [f.name] + plt.rcParams.get("font.sans-serif", [])
            plt.rcParams["axes.unicode_minus"] = False
            return f.name

    _cached_chinese_font = "DejaVu Sans"
    return None


def _fig_to_base64(fig: plt.Figure) -> str:
    """Convert matplotlib figure to base64-encoded PNG string."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return img_base64


def generate_price_chart(
    stock_code: str,
    price_df: Optional[pd.DataFrame],
    days: int = 60,
) -> Optional[str]:
    """Generate a price trend line chart.

    Args:
        stock_code: Stock code for title
        price_df: DataFrame with price data (must contain '日期' and '收盘' columns)
        days: Number of recent days to plot

    Returns:
        Base64-encoded PNG string, or None if data unavailable
    """
    if price_df is None or price_df.empty:
        logger.warning(f"Price data unavailable for {stock_code}, skipping chart")
        return None

    _setup_chinese_font()

    # Normalize column names — akshare returns Chinese column names
    date_col = next((c for c in price_df.columns if "日期" in c or "date" in c.lower()), None)
    close_col = next((c for c in price_df.columns if "收盘" in c or "close" in c.lower()), None)

    if date_col is None or close_col is None:
        logger.warning(f"Required columns not found in price_df: {price_df.columns.tolist()}")
        return None

    df = price_df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col).tail(days)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df[date_col], df[close_col].astype(float), color="#2563eb", linewidth=1.5)
    ax.fill_between(df[date_col], df[close_col].astype(float), alpha=0.15, color="#2563eb")

    ax.set_title(f"{stock_code} 近{len(df)}日收盘价走势", fontsize=14, fontweight="bold")
    ax.set_xlabel("日期", fontsize=11)
    ax.set_ylabel("收盘价 (元)", fontsize=11)
    ax.grid(True, alpha=0.3, linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    return _fig_to_base64(fig)


def generate_kline_chart(
    stock_code: str,
    price_df: Optional[pd.DataFrame],
    days: int = 30,
) -> Optional[str]:
    """Generate a K-line (candlestick) chart using matplotlib.

    Args:
        stock_code: Stock code for title
        price_df: DataFrame with OHLCV data (日期, 开盘, 收盘, 最高, 最低)
        days: Number of recent days to plot

    Returns:
        Base64-encoded PNG string, or None if data unavailable
    """
    if price_df is None or price_df.empty:
        return None

    _setup_chinese_font()

    # Map expected Chinese columns
    col_map = {}
    for expected in ["日期", "开盘", "收盘", "最高", "最低"]:
        found = next((c for c in price_df.columns if expected in c), None)
        if found:
            col_map[expected] = found

    required = ["日期", "开盘", "收盘", "最高", "最低"]
    if not all(k in col_map for k in required):
        logger.warning(f"K-line requires OHLCV columns, got: {price_df.columns.tolist()}")
        return None

    df = price_df.copy()
    df[col_map["日期"]] = pd.to_datetime(df[col_map["日期"]])
    df = df.sort_values(col_map["日期"]).tail(days).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(12, 5))

    for idx, row in df.iterrows():
        open_p = float(row[col_map["开盘"]])
        close_p = float(row[col_map["收盘"]])
        high_p = float(row[col_map["最高"]])
        low_p = float(row[col_map["最低"]])

        color = "#ef4444" if close_p >= open_p else "#22c55e"

        # Body
        ax.bar(
            idx,
            close_p - open_p,
            bottom=open_p,
            color=color,
            width=0.6,
            edgecolor=color,
        )
        # Wick
        ax.plot([idx, idx], [low_p, high_p], color=color, linewidth=0.8)

    ax.set_title(f"{stock_code} 近{len(df)}日K线图", fontsize=14, fontweight="bold")
    ax.set_xlabel("交易日", fontsize=11)
    ax.set_ylabel("价格 (元)", fontsize=11)
    ax.set_xticks(range(0, len(df), max(1, len(df) // 6)))
    ax.set_xticklabels(
        [df[col_map["日期"]].iloc[i].strftime("%m-%d") for i in range(0, len(df), max(1, len(df) // 6))],
        rotation=30,
        ha="right",
    )
    ax.grid(True, alpha=0.3, linestyle="--")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    return _fig_to_base64(fig)


def generate_financial_radar(
    stock_code: str,
    financial_data: Optional[Dict[str, Any]],
) -> Optional[str]:
    """Generate a radar chart for financial metrics.

    Uses available metrics: revenue, net_profit, gross_margin, roe, eps.
    Normalizes each to a 0-100 scale based on reasonable industry ranges.

    Args:
        stock_code: Stock code for title
        financial_data: Dict with financial metrics

    Returns:
        Base64-encoded PNG string, or None if data unavailable
    """
    if not financial_data:
        logger.warning(f"Financial data unavailable for {stock_code}, skipping radar chart")
        return None

    _setup_chinese_font()

    # Define metrics, their labels, and normalization ranges
    metric_config = [
        ("revenue", "营收(亿)", (0, 500)),
        ("net_profit", "净利润(亿)", (0, 100)),
        ("gross_margin", "毛利率(%)", (0, 80)),
        ("roe", "ROE(%)", (0, 30)),
        ("eps", "EPS", (0, 10)),
    ]

    labels = []
    values = []
    for key, label, (min_val, max_val) in metric_config:
        val = financial_data.get(key)
        if val is not None:
            labels.append(label)
            normalized = min(100, max(0, (float(val) - min_val) / (max_val - min_val) * 100))
            values.append(normalized)

    if len(values) < 3:
        logger.warning(f"Insufficient financial metrics for radar chart: {financial_data}")
        return None

    # Close the polygon
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values_plot = values + [values[0]]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
    ax.fill(angles, values_plot, color="#3b82f6", alpha=0.25)
    ax.plot(angles, values_plot, color="#3b82f6", linewidth=2)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(["20", "40", "60", "80", "100"], fontsize=8, color="gray")
    ax.set_title(f"{stock_code} 财务指标雷达", fontsize=14, fontweight="bold", pad=20)

    fig.tight_layout()
    return _fig_to_base64(fig)


def generate_peer_valuation_chart(
    stock_code: str,
    peer_data: Optional[Dict[str, Any]],
) -> Optional[str]:
    """Generate a peer valuation comparison chart.

    Shows PE-TTM and PB comparison across peer companies.
    """
    if not peer_data:
        return None

    peers = peer_data.get("peers", [])
    if not peers:
        return None

    _setup_chinese_font()

    # Prepare data
    names = []
    pes = []
    pbs = []
    is_target = []

    target = peer_data.get("target", {})
    target_code = target.get("stock_code", stock_code.split(".")[0]) if target else stock_code.split(".")[0]

    for p in peers:
        code = p.get("stock_code", "")
        pe = p.get("pe_ttm")
        pb = p.get("pb")
        if pe is not None and pb is not None:
            names.append(code)
            pes.append(float(pe))
            pbs.append(float(pb))
            is_target.append(code == target_code)

    if len(names) < 2:
        return None

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # PE comparison
    colors1 = ["#ef4444" if t else "#3b82f6" for t in is_target]
    bars1 = ax1.barh(names, pes, color=colors1, edgecolor="white", linewidth=0.5)
    ax1.set_xlabel("PE-TTM", fontsize=11)
    ax1.set_title("同行 PE-TTM 对比", fontsize=13, fontweight="bold")
    ax1.axvline(np.median(pes), color="#999", linestyle="--", alpha=0.7, label=f"中位数: {np.median(pes):.1f}")
    ax1.legend(fontsize=9)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # PB comparison
    colors2 = ["#ef4444" if t else "#10b981" for t in is_target]
    bars2 = ax2.barh(names, pbs, color=colors2, edgecolor="white", linewidth=0.5)
    ax2.set_xlabel("PB", fontsize=11)
    ax2.set_title("同行 PB 对比", fontsize=13, fontweight="bold")
    ax2.axvline(np.median(pbs), color="#999", linestyle="--", alpha=0.7, label=f"中位数: {np.median(pbs):.1f}")
    ax2.legend(fontsize=9)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(f"{stock_code} 估值联动 — 同行对比", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    return _fig_to_base64(fig)


def generate_all_charts(
    stock_code: str,
    price_df: Optional[pd.DataFrame],
    financial_data: Optional[Dict[str, Any]],
    peer_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Optional[str]]:
    """Generate all available charts and return as a dict.

    Returns:
        Dict with keys: price_trend, kline, financial_radar, peer_valuation
        Values are base64 PNG strings or None
    """
    return {
        "price_trend": generate_price_chart(stock_code, price_df),
        "kline": generate_kline_chart(stock_code, price_df, days=30),
        "financial_radar": generate_financial_radar(stock_code, financial_data),
        "peer_valuation": generate_peer_valuation_chart(stock_code, peer_data),
    }


def embed_chart_in_markdown(base64_img: str, alt_text: str = "chart") -> str:
    """Convert a base64 image string to a Markdown image tag."""
    return f"![{alt_text}](data:image/png;base64,{base64_img})"
