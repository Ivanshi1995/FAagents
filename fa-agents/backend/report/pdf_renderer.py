"""PDF report renderer.

Converts Markdown research reports to professionally formatted PDF.

Primary engine: weasyprint (CSS Paged Media)
Fallback: returns styled HTML for browser print-to-PDF

Docker note: weasyprint requires system packages:
  apt-get install -y libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0
"""

import io
import os
import platform
from typing import Optional, Tuple

# macOS: auto-detect Homebrew lib path for weasyprint
if platform.system() == "Darwin":
    for brew_lib in ["/opt/homebrew/lib", "/usr/local/lib"]:
        if os.path.exists(brew_lib):
            os.environ.setdefault("DYLD_LIBRARY_PATH", brew_lib)
            if brew_lib not in os.environ.get("DYLD_LIBRARY_PATH", ""):
                os.environ["DYLD_LIBRARY_PATH"] = brew_lib + ":" + os.environ.get("DYLD_LIBRARY_PATH", "")
            break

import markdown
from markdown.extensions import fenced_code, tables

from core.logging import get_logger

logger = get_logger(__name__)

# Professional report CSS template
REPORT_CSS = """
@page {
    size: A4;
    margin: 2.5cm 2cm 2.5cm 2cm;
    @bottom-center {
        content: counter(page);
        font-size: 9pt;
        color: #666;
    }
}

body {
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", sans-serif;
    font-size: 10.5pt;
    line-height: 1.7;
    color: #333;
}

h1 {
    font-size: 18pt;
    font-weight: bold;
    color: #1a1a1a;
    border-bottom: 2px solid #2563eb;
    padding-bottom: 0.3em;
    margin-top: 0;
    margin-bottom: 1em;
}

h2 {
    font-size: 14pt;
    font-weight: bold;
    color: #1a1a1a;
    border-left: 4px solid #2563eb;
    padding-left: 0.5em;
    margin-top: 1.5em;
    margin-bottom: 0.8em;
}

h3 {
    font-size: 12pt;
    font-weight: bold;
    color: #333;
    margin-top: 1.2em;
    margin-bottom: 0.6em;
}

p {
    margin: 0.6em 0;
    text-align: justify;
}

blockquote {
    margin: 1em 0;
    padding: 0.8em 1em;
    background: #f8f9fa;
    border-left: 4px solid #2563eb;
    color: #555;
}

blockquote p {
    margin: 0.3em 0;
}

ul, ol {
    margin: 0.6em 0;
    padding-left: 1.5em;
}

li {
    margin: 0.3em 0;
}

img {
    max-width: 100%;
    height: auto;
    display: block;
    margin: 1em auto;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 1em 0;
    font-size: 9.5pt;
}

th, td {
    border: 1px solid #ddd;
    padding: 0.5em 0.8em;
    text-align: left;
}

th {
    background: #f0f4f8;
    font-weight: bold;
}

tr:nth-child(even) {
    background: #fafbfc;
}

hr {
    border: none;
    border-top: 1px solid #e0e0e0;
    margin: 1.5em 0;
}

strong {
    color: #1a1a1a;
}

code {
    background: #f4f4f4;
    padding: 0.15em 0.4em;
    border-radius: 3px;
    font-size: 9pt;
    font-family: "SF Mono", "Consolas", monospace;
}
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>{css}</style>
</head>
<body>
{body}
</body>
</html>
"""


def _markdown_to_html(md_content: str, title: str = "投研报告") -> str:
    """Convert markdown to styled HTML."""
    md = markdown.Markdown(extensions=["fenced_code", "tables", "nl2br"])
    body_html = md.convert(md_content)
    return HTML_TEMPLATE.format(title=title, css=REPORT_CSS, body=body_html)


def render_pdf(
    md_content: str,
    title: str = "投研报告",
) -> Tuple[Optional[bytes], Optional[str]]:
    """Render markdown report to PDF.

    Args:
        md_content: Markdown report content
        title: Document title

    Returns:
        Tuple of (pdf_bytes, error_message).
        pdf_bytes is None if rendering failed (check error_message).
    """
    html_content = _markdown_to_html(md_content, title)

    # Try weasyprint first
    try:
        from weasyprint import HTML, CSS

        pdf_bytes = HTML(string=html_content).write_pdf()
        logger.info(f"PDF rendered via weasyprint: {len(pdf_bytes)} bytes")
        return pdf_bytes, None

    except Exception as e:
        logger.warning(f"weasyprint PDF rendering failed: {e}")

    # Fallback: return HTML for browser print
    return None, html_content


def render_pdf_or_html(
    md_content: str,
    title: str = "投研报告",
) -> Tuple[str, bytes]:
    """Render report to PDF if possible, otherwise return styled HTML.

    Returns:
        Tuple of (content_type, content_bytes).
        content_type is either "application/pdf" or "text/html".
    """
    pdf_bytes, fallback_html = render_pdf(md_content, title)

    if pdf_bytes is not None:
        return "application/pdf", pdf_bytes

    html_bytes = fallback_html.encode("utf-8") if fallback_html else _markdown_to_html(md_content, title).encode("utf-8")
    return "text/html", html_bytes
