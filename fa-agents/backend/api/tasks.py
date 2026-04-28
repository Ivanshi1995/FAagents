from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from models.crud import TaskCRUD

router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskInfo(BaseModel):
    task_id: str
    stock_code: str
    stock_name: Optional[str]
    task_type: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime]
    token_usage: int
    duration_seconds: Optional[float]

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    tasks: List[TaskInfo]
    total: int
    limit: int
    offset: int


@router.get("", response_model=TaskListResponse)
async def list_tasks(limit: int = 20, offset: int = 0):
    """获取任务列表（支持分页）"""
    total = TaskCRUD.count_tasks()
    tasks = TaskCRUD.list_tasks(limit=limit, offset=offset)
    return TaskListResponse(
        tasks=[
            TaskInfo(
                task_id=t.id,
                stock_code=t.stock_code,
                stock_name=t.stock_name,
                task_type=t.task_type,
                status=t.status,
                created_at=t.created_at,
                completed_at=t.completed_at,
                token_usage=t.token_usage or 0,
                duration_seconds=t.duration_seconds,
            )
            for t in tasks
        ],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{task_id}")
async def get_task(task_id: str):
    """获取任务详情"""
    task = TaskCRUD.get_task(task_id)
    if not task:
        return {"error": "任务不存在"}
    return {
        "task_id": task.id,
        "stock_code": task.stock_code,
        "stock_name": task.stock_name,
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
        "token_usage": task.token_usage,
        "duration_seconds": task.duration_seconds,
        "error_message": task.error_message,
    }
