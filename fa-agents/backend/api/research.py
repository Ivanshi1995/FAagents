from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid
import time
import io

from core.config import settings
from core.logging import get_logger
from graph.builder import build_research_graph
from graph.state import ResearchState
from utils.token_tracker import TokenTracker
from models.crud import TaskCRUD, ReportCRUD
from report.generator import ReportGenerator
from report.pdf_renderer import render_pdf_or_html
import base64

router = APIRouter(prefix="/research", tags=["research"])
logger = get_logger(__name__)


class StockResearchRequest(BaseModel):
    stock_code: str
    stock_name: Optional[str] = None


class ResearchResponse(BaseModel):
    task_id: str
    status: str
    message: str


class ResearchResult(BaseModel):
    task_id: str
    stock_code: str
    stock_name: Optional[str]
    status: str
    report: Optional[str]
    token_usage: int
    error: Optional[str]

    # Structured analysis data
    fundamental_structured: Optional[Dict[str, Any]] = None
    sentiment_structured: Optional[Dict[str, Any]] = None
    strategist_structured: Optional[Dict[str, Any]] = None


def _run_research_task(task_id: str, stock_code: str, stock_name: Optional[str], task_type: str = "stock_research"):
    """后台执行投研任务.

    由 BackgroundTasks 调用，在请求返回后异步执行。
    """
    start_time = time.time()
    logger.info(f"Background task started: {task_id} for {stock_code} (type={task_type})")

    # 更新任务状态为运行中
    TaskCRUD.update_task_status(
        task_id=task_id,
        status="running",
    )

    # 初始化状态
    initial_state: ResearchState = {
        "task_id": task_id,
        "stock_code": stock_code,
        "stock_name": stock_name or stock_code,
        "task_type": task_type,
        "financial_data": None,
        "price_data": None,
        "news_data": None,
        "market_sentiment": None,
        "fundamental_analysis": None,
        "sentiment_analysis": None,
        "ipo_analysis": None,
        "seo_analysis": None,
        "bull_view": None,
        "bear_view": None,
        "neutral_view": None,
        "final_conclusion": None,
        "risk_level": None,
        "valuation_linkage": None,
        "peer_data": None,
        "earnings_forecast": None,
        "earnings_forecast_structured": None,
        "valuation_pricing": None,
        "valuation_pricing_structured": None,
        "target_price": None,
        "deep_research": None,
        "deep_research_structured": None,
        "investment_recommendation": None,
        "investment_recommendation_structured": None,
        "report": None,
        "report_markdown": None,
        "token_usage": 0,
        "status": "pending",
        "error": None,
    }

    tracker = TokenTracker(max_tokens=30000)
    graph = build_research_graph(tracker, llm_provider=settings.llm_provider)

    try:
        # 执行工作流
        result = graph.invoke(initial_state)

        # 添加Token统计
        result["token_summary"] = tracker.get_summary()
        result["token_usage"] = tracker.total_tokens

        # 生成报告
        generator = ReportGenerator()
        report_content = generator.generate(result)
        result["report"] = report_content
        result["report_markdown"] = report_content

        # 预渲染PDF（避免下载时实时渲染导致超时）
        pdf_base64 = None
        try:
            content_type, pdf_bytes = render_pdf_or_html(
                report_content,
                title=f"{stock_name or stock_code}_投研报告",
            )
            if content_type == "application/pdf":
                pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")
                logger.info(f"PDF pre-rendered: {len(pdf_bytes)} bytes for {task_id}")
        except Exception as e:
            logger.warning(f"PDF pre-render failed for {task_id}: {e}")

        # 保存报告到数据库
        duration = time.time() - start_time
        metadata_json = {
            "token_summary": tracker.get_summary(),
            "duration_seconds": duration,
        }
        if pdf_base64:
            metadata_json["pdf_base64"] = pdf_base64
        if result.get("fundamental_structured"):
            metadata_json["has_structured_fundamental"] = True
        if result.get("sentiment_structured"):
            metadata_json["has_structured_sentiment"] = True
        if result.get("strategist_structured"):
            metadata_json["has_structured_strategist"] = True

        ReportCRUD.create_report(
            report_id=str(uuid.uuid4())[:8],
            task_id=task_id,
            stock_code=stock_code,
            report_type="stock_research",
            content=report_content,
            bull_view=result.get("bull_view"),
            bear_view=result.get("bear_view"),
            neutral_view=result.get("neutral_view"),
            final_conclusion=result.get("final_conclusion"),
            risk_level=result.get("risk_level"),
            metadata_json=metadata_json,
        )

        logger.info(
            f"Background task completed: {task_id}, tokens={tracker.total_tokens}, duration={duration:.1f}s"
        )

        # 更新任务状态
        TaskCRUD.update_task_status(
            task_id=task_id,
            status="completed",
            token_usage=tracker.total_tokens,
            duration_seconds=duration,
        )
    except Exception as e:
        duration = time.time() - start_time
        error_msg = str(e)
        logger.error(
            f"Background task failed: {task_id}, error={error_msg}", exc_info=True
        )

        TaskCRUD.update_task_status(
            task_id=task_id,
            status="failed",
            token_usage=tracker.total_tokens,
            duration_seconds=duration,
            error_message=error_msg,
        )


@router.post("/stock", response_model=ResearchResponse)
async def create_stock_research(
    request: StockResearchRequest, background_tasks: BackgroundTasks
):
    """创建个股投研任务.

    任务在后台异步执行，接口立即返回 task_id 和 pending 状态。
    客户端可通过 GET /research/status/{task_id} 轮询进度。
    """
    task_id = str(uuid.uuid4())[:8]

    # 创建任务记录（初始状态为 pending）
    TaskCRUD.create_task(
        task_id=task_id,
        stock_code=request.stock_code,
        stock_name=request.stock_name or request.stock_code,
        task_type="stock_research",
    )

    # 提交后台任务
    background_tasks.add_task(
        _run_research_task,
        task_id=task_id,
        stock_code=request.stock_code,
        stock_name=request.stock_name,
        task_type="stock_research",
    )

    logger.info(f"Research task queued: {task_id} for {request.stock_code}")

    return ResearchResponse(
        task_id=task_id,
        status="pending",
        message="任务已创建，正在后台执行",
    )


@router.post("/ipo", response_model=ResearchResponse)
async def create_ipo_research(
    request: StockResearchRequest, background_tasks: BackgroundTasks
):
    """创建IPO投研任务."""
    task_id = str(uuid.uuid4())[:8]

    TaskCRUD.create_task(
        task_id=task_id,
        stock_code=request.stock_code,
        stock_name=request.stock_name or request.stock_code,
        task_type="ipo_research",
    )

    background_tasks.add_task(
        _run_research_task,
        task_id=task_id,
        stock_code=request.stock_code,
        stock_name=request.stock_name,
        task_type="ipo_research",
    )

    logger.info(f"IPO research task queued: {task_id} for {request.stock_code}")

    return ResearchResponse(
        task_id=task_id,
        status="pending",
        message="IPO投研任务已创建，正在后台执行",
    )


@router.post("/seo", response_model=ResearchResponse)
async def create_seo_research(
    request: StockResearchRequest, background_tasks: BackgroundTasks
):
    """创建定增投研任务."""
    task_id = str(uuid.uuid4())[:8]

    TaskCRUD.create_task(
        task_id=task_id,
        stock_code=request.stock_code,
        stock_name=request.stock_name or request.stock_code,
        task_type="seo_research",
    )

    background_tasks.add_task(
        _run_research_task,
        task_id=task_id,
        stock_code=request.stock_code,
        stock_name=request.stock_name,
        task_type="seo_research",
    )

    logger.info(f"SEO research task queued: {task_id} for {request.stock_code}")

    return ResearchResponse(
        task_id=task_id,
        status="pending",
        message="定增投研任务已创建，正在后台执行",
    )


@router.get("/status/{task_id}")
async def get_research_status(task_id: str):
    """获取投研任务状态（轻量级轮询接口）."""
    task = TaskCRUD.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    return {
        "task_id": task_id,
        "status": task.status,
        "task_type": task.task_type,
        "stock_code": task.stock_code,
        "stock_name": task.stock_name,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
        "duration_seconds": task.duration_seconds,
        "token_usage": task.token_usage or 0,
        "error": task.error_message,
    }


@router.get("/result/{task_id}", response_model=ResearchResult)
async def get_research_result(task_id: str):
    """获取投研结果（完整报告）."""
    # 查询任务
    task = TaskCRUD.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    # 查询报告
    report = ReportCRUD.get_report_by_task(task_id)

    # 从报告元数据解析结构化数据可用性
    fundamental_structured = None
    sentiment_structured = None
    strategist_structured = None

    if report and report.metadata_json:
        # 目前仅通过元数据标记表示结构化数据可用性
        # 实际结构化数据存储在 state 中，这里返回 None
        # 后续可扩展为从独立存储读取结构化数据
        pass

    logger.debug(f"Returning research result for task {task_id}, status={task.status}")

    return ResearchResult(
        task_id=task_id,
        stock_code=task.stock_code,
        stock_name=task.stock_name,
        status=task.status,
        report=report.content if report else None,
        token_usage=task.token_usage or 0,
        error=task.error_message,
        fundamental_structured=fundamental_structured,
        sentiment_structured=sentiment_structured,
        strategist_structured=strategist_structured,
    )


@router.get("/download/{task_id}")
async def download_research_report(task_id: str):
    """下载投研报告（PDF优先，不可用则返回HTML）."""
    task = TaskCRUD.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    report = ReportCRUD.get_report_by_task(task_id)
    if not report or not report.content:
        raise HTTPException(status_code=404, detail="报告尚未生成")

    title = f"{task.stock_name or task.stock_code}_投研报告"

    # 优先使用预渲染的PDF（避免实时渲染超时）
    pdf_base64 = None
    if report.metadata_json and isinstance(report.metadata_json, dict):
        pdf_base64 = report.metadata_json.get("pdf_base64")

    if pdf_base64:
        # 使用预渲染PDF
        content_type = "application/pdf"
        content_bytes = base64.b64decode(pdf_base64)
        logger.debug(f"Serving pre-rendered PDF for {task_id}: {len(content_bytes)} bytes")
    else:
        # 实时渲染（降级）
        content_type, content_bytes = render_pdf_or_html(report.content, title=title)

    extension = "pdf" if content_type == "application/pdf" else "html"
    filename = f"{task.stock_code or 'report'}_{task.stock_name or 'research'}.{extension}"
    # Use RFC 5987 encoding for non-ASCII filenames
    from urllib.parse import quote
    encoded_filename = quote(filename)

    from fastapi.responses import StreamingResponse
    return StreamingResponse(
        io.BytesIO(content_bytes),
        media_type=content_type,
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"},
    )
