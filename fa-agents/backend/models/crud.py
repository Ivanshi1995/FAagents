from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from datetime import datetime
from typing import Optional, Dict, Any, List

from models.schemas import Base, ResearchTask, ResearchReport, engine, SessionLocal


def get_db() -> Session:
    """获取数据库会话"""
    db = SessionLocal()
    try:
        return db
    except Exception:
        db.close()
        raise


class TaskCRUD:
    """任务CRUD操作"""

    @staticmethod
    def create_task(
        task_id: str,
        stock_code: str,
        stock_name: str,
        task_type: str = "stock_research",
    ) -> ResearchTask:
        """创建任务记录"""
        db = get_db()
        try:
            task = ResearchTask(
                id=task_id,
                stock_code=stock_code,
                stock_name=stock_name,
                task_type=task_type,
                status="running",
            )
            db.add(task)
            db.commit()
            db.refresh(task)
            return task
        finally:
            db.close()

    @staticmethod
    def update_task_status(
        task_id: str,
        status: str,
        token_usage: int = 0,
        duration_seconds: float = 0,
        error_message: str = None,
    ) -> Optional[ResearchTask]:
        """更新任务状态"""
        db = get_db()
        try:
            task = db.query(ResearchTask).filter(ResearchTask.id == task_id).first()
            if task:
                task.status = status
                task.token_usage = token_usage
                task.duration_seconds = duration_seconds
                if status in ("completed", "failed"):
                    task.completed_at = datetime.utcnow()
                if error_message:
                    task.error_message = error_message
                db.commit()
                db.refresh(task)
            return task
        finally:
            db.close()

    @staticmethod
    def get_task(task_id: str) -> Optional[ResearchTask]:
        """获取任务详情"""
        db = get_db()
        try:
            return db.query(ResearchTask).filter(ResearchTask.id == task_id).first()
        finally:
            db.close()

    @staticmethod
    def list_tasks(limit: int = 20, offset: int = 0) -> List[ResearchTask]:
        """获取任务列表"""
        db = get_db()
        try:
            return (
                db.query(ResearchTask)
                .order_by(ResearchTask.created_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )
        finally:
            db.close()

    @staticmethod
    def count_tasks() -> int:
        """获取任务总数"""
        db = get_db()
        try:
            return db.query(ResearchTask).count()
        finally:
            db.close()


class ReportCRUD:
    """报告CRUD操作"""

    @staticmethod
    def create_report(
        report_id: str,
        task_id: str,
        stock_code: str,
        report_type: str = "stock_research",
        content: str = None,
        bull_view: str = None,
        bear_view: str = None,
        neutral_view: str = None,
        final_conclusion: str = None,
        risk_level: str = None,
        metadata_json: Dict = None,
    ) -> ResearchReport:
        """创建报告记录"""
        db = get_db()
        try:
            report = ResearchReport(
                id=report_id,
                task_id=task_id,
                stock_code=stock_code,
                report_type=report_type,
                content=content,
                bull_view=bull_view,
                bear_view=bear_view,
                neutral_view=neutral_view,
                final_conclusion=final_conclusion,
                risk_level=risk_level,
                metadata_json=metadata_json,
            )
            db.add(report)
            db.commit()
            db.refresh(report)
            return report
        finally:
            db.close()

    @staticmethod
    def get_report_by_task(task_id: str) -> Optional[ResearchReport]:
        """通过任务ID获取报告"""
        db = get_db()
        try:
            return (
                db.query(ResearchReport)
                .filter(ResearchReport.task_id == task_id)
                .first()
            )
        finally:
            db.close()

    @staticmethod
    def get_report(report_id: str) -> Optional[ResearchReport]:
        """获取报告详情"""
        db = get_db()
        try:
            return db.query(ResearchReport).filter(ResearchReport.id == report_id).first()
        finally:
            db.close()

    @staticmethod
    def list_reports(limit: int = 20, offset: int = 0) -> List[ResearchReport]:
        """获取报告列表"""
        db = get_db()
        try:
            return (
                db.query(ResearchReport)
                .order_by(ResearchReport.created_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )
        finally:
            db.close()

    @staticmethod
    def count_reports() -> int:
        """获取报告总数"""
        db = get_db()
        try:
            return db.query(ResearchReport).count()
        finally:
            db.close()
