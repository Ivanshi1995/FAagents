from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.research import router as research_router
from api.tasks import router as tasks_router
from api.reports import router as reports_router
from core.config import settings
from core.exceptions import (
    FAAgentsException,
    AgentException,
    DataSourceException,
    LLMProviderException,
    ValidationException,
    TokenBudgetExceeded,
    TaskTimeout,
)
from core.logging import configure_logging, get_logger

app = FastAPI(
    title="FA Agents - 一二级市场一体化投研Agent",
    description="基于多智能体协同的投研分析平台 MVP",
    version="0.1.0",
)

logger = get_logger(__name__)

# Configure logging on startup
configure_logging(level=settings.log_level, format=settings.log_format)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(research_router)
app.include_router(tasks_router)
app.include_router(reports_router)


@app.exception_handler(FAAgentsException)
async def fa_agents_exception_handler(request: Request, exc: FAAgentsException):
    """Handle all FA Agents base exceptions."""
    logger.error(f"FAAgentsException: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=500,
        content={
            "error": exc.__class__.__name__,
            "message": str(exc),
            "code": "INTERNAL_ERROR",
        },
    )


@app.exception_handler(AgentException)
async def agent_exception_handler(request: Request, exc: AgentException):
    """Handle agent execution errors."""
    logger.error(f"AgentException: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=502,
        content={
            "error": "AgentError",
            "message": str(exc),
            "code": "AGENT_EXECUTION_FAILED",
        },
    )


@app.exception_handler(LLMProviderException)
async def llm_provider_exception_handler(request: Request, exc: LLMProviderException):
    """Handle LLM provider errors."""
    logger.error(f"LLMProviderException: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=503,
        content={
            "error": "LLMProviderError",
            "message": "LLM service temporarily unavailable",
            "code": "LLM_UNAVAILABLE",
        },
    )


@app.exception_handler(ValidationException)
async def validation_exception_handler(request: Request, exc: ValidationException):
    """Handle structured output validation errors."""
    logger.error(f"ValidationException: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "message": "Agent output validation failed",
            "code": "OUTPUT_VALIDATION_FAILED",
        },
    )


@app.exception_handler(DataSourceException)
async def data_source_exception_handler(request: Request, exc: DataSourceException):
    """Handle data source errors."""
    logger.error(f"DataSourceException: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=503,
        content={
            "error": "DataSourceError",
            "message": str(exc),
            "code": "DATA_FETCH_FAILED",
        },
    )


@app.exception_handler(TokenBudgetExceeded)
async def token_budget_exception_handler(request: Request, exc: TokenBudgetExceeded):
    """Handle token budget exceeded."""
    logger.warning(f"TokenBudgetExceeded: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=429,
        content={
            "error": "TokenBudgetExceeded",
            "message": "Token budget exhausted for this task",
            "code": "TOKEN_BUDGET_EXHAUSTED",
        },
    )


@app.exception_handler(TaskTimeout)
async def task_timeout_exception_handler(request: Request, exc: TaskTimeout):
    """Handle task timeout."""
    logger.error(f"TaskTimeout: {exc}", extra={"path": request.url.path})
    return JSONResponse(
        status_code=504,
        content={
            "error": "TaskTimeout",
            "message": str(exc),
            "code": "TASK_TIMEOUT",
        },
    )


@app.get("/")
async def root():
    return {
        "name": "FA Agents",
        "version": "0.1.0",
        "status": "running",
        "features": [
            "个股投研分析",
            "基本面深度研究",
            "舆情情绪分析",
            "多立场观点辩论",
            "投研报告生成",
        ],
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
