from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from models.crud import ReportCRUD

router = APIRouter(prefix="/reports", tags=["reports"])


class ReportResponse(BaseModel):
    report_id: str
    task_id: str
    stock_code: str
    report_type: str
    content: Optional[str]
    risk_level: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ReportListResponse(BaseModel):
    reports: List[ReportResponse]
    total: int
    limit: int
    offset: int


@router.get("", response_model=ReportListResponse)
async def list_reports(limit: int = 20, offset: int = 0):
    """获取报告列表（支持分页）"""
    total = ReportCRUD.count_reports()
    reports = ReportCRUD.list_reports(limit=limit, offset=offset)
    return ReportListResponse(
        reports=[
            ReportResponse(
                report_id=r.id,
                task_id=r.task_id,
                stock_code=r.stock_code,
                report_type=r.report_type,
                content=r.content[:500] + "..." if r.content and len(r.content) > 500 else r.content,
                risk_level=r.risk_level,
                created_at=r.created_at,
            )
            for r in reports
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{report_id}")
async def get_report(report_id: str):
    """获取报告详情"""
    report = ReportCRUD.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    return {
        "report_id": report.id,
        "task_id": report.task_id,
        "stock_code": report.stock_code,
        "report_type": report.report_type,
        "content": report.content,
        "bull_view": report.bull_view,
        "bear_view": report.bear_view,
        "neutral_view": report.neutral_view,
        "final_conclusion": report.final_conclusion,
        "risk_level": report.risk_level,
        "created_at": report.created_at.isoformat() if report.created_at else None,
        "metadata": report.metadata_json,
    }


@router.get("/{report_id}/download")
async def download_report(report_id: str):
    """下载报告为 Markdown 文件."""
    report = ReportCRUD.get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")

    date_str = report.created_at.strftime("%Y%m%d") if report.created_at else "unknown"
    filename = f"{report.stock_code}_{date_str}_report.md"

    return PlainTextResponse(
        content=report.content or "",
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
