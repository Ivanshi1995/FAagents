# Coding Conventions

**Analysis Date:** 2026-04-23

## Naming Patterns

**Files:**
- Module files use `snake_case.py` (e.g., `token_tracker.py`, `text_processor.py`)
- Package directories use `snake_case` (e.g., `data_manager/`, `akshare_client/`)
- `__init__.py` files present in all packages (empty or minimal)

**Classes:**
- Use `PascalCase` for class names
- Examples: `BaseAgent`, `TokenTracker`, `TextProcessor`, `TushareClient`, `ResearchState`
- Exception classes end with `Exception`: `FAAgentsException`, `DataSourceException`

**Functions/Methods:**
- Use `snake_case` for function and method names
- Examples: `get_stock_basic()`, `compress_financial_data()`, `_safe_call()`
- Private methods prefixed with underscore: `_build_prompt()`, `_call_llm()`, `_generate_views()`

**Variables:**
- Use `snake_case` for variables
- Type hints consistently used: `stock_code: str`, `data: Dict[str, Any]`
- Constants in module-level use descriptive names: `STOCK_NAME_MAP`

**Database Models:**
- Table classes use `PascalCase` matching table purpose: `ResearchTask`, `ResearchReport`
- Column names use `snake_case`: `stock_code`, `created_at`, `metadata_json`

## Code Style

**Formatting:**
- 4-space indentation
- 88-100 character line length (observed in practice)
- No explicit formatter config detected (no `.black`, `.autopep8` files)

**Import Organization:**
1. Standard library imports (e.g., `import json`, `import uuid`, `from typing import ...`)
2. Third-party imports (e.g., `from fastapi import ...`, `import pandas as pd`)
3. Local application imports (e.g., `from core.config import settings`, `from agents.base import BaseAgent`)

**Type Hints:**
- Extensive use of type hints throughout codebase
- Common patterns:
  - `def run(self, state: Dict[str, Any]) -> Dict[str, Any]:`
  - `def get_stock_basic(self, stock_code: str) -> Optional[Dict[str, Any]]:`
  - `tracker: TokenTracker = None` for optional parameters
- Use `typing` module: `Optional`, `Dict`, `List`, `Any`, `TypedDict`

**TypedDict Usage:**
- State definitions use `TypedDict` for LangGraph: `/Users/mac/FAagents/fa-agents/backend/graph/state.py`
- All fields explicitly typed with `Optional[]` for nullable fields

## Documentation Patterns

**Docstrings:**
- Use triple-double quotes `"""` for docstrings
- Brief description following class/function definition
- Examples:
  ```python
  class BaseAgent(ABC):
      """Agent基类 - 使用Ollama generate API（比chat更稳定）"""
  ```
  ```python
  def clean_text(text: str) -> str:
      """清洗文本：删除无效字符"""
  ```

**Comments:**
- Inline comments use `# ` prefix with Chinese descriptions
- Section comments for logical blocks:
  ```python
  # 获取数据
  # 构建提示词
  # 调用LLM
  ```

**Pydantic Models:**
- API request/response schemas documented with field names
- Use `class Config: from_attributes = True` for ORM compatibility
- Located in `/Users/mac/FAagents/fa-agents/backend/api/*.py`

## Error Handling

**Exception Hierarchy:**
- Base exception: `FAAgentsException` in `/Users/mac/FAagents/fa-agents/backend/core/exceptions.py`
- Specialized exceptions:
  - `DataSourceException` - Data source errors
  - `AgentException` - Agent execution errors
  - `TokenBudgetExceeded` - Token limit exceeded
  - `TaskTimeout` - Task execution timeout

**Error Handling Patterns:**

1. **Graceful Degradation in Data Clients:**
   ```python
   def _safe_call(self, func, **kwargs):
       """安全调用，异常时返回None"""
       try:
           df = func(**kwargs)
           if df is None or df.empty:
               return None
           return df
       except Exception as e:
           raise DataSourceException(f"Tushare API error: {e}")
   ```

2. **API Error Handling:**
   ```python
   try:
       result = graph.invoke(initial_state)
       # ... success logic
   except Exception as e:
       # Update task to failed status
       TaskCRUD.update_task_status(
           task_id=task_id,
           status="failed",
           error_message=str(e),
       )
   ```

3. **Defensive Returns:**
   - Return `None` for missing data: `if not financial: return None`
   - Return empty structures when appropriate: `return []`, `return {}`
   - Return error messages in analysis results: `return {"fundamental_analysis": "[财务数据获取失败]", "status": "running"}`

**HTTP Exceptions:**
- Use FastAPI's `HTTPException` for API errors:
  ```python
  raise HTTPException(status_code=404, detail="任务不存在")
  ```

## Module Design

**Singleton Pattern:**
- Module-level singleton instances at bottom of files:
  ```python
  tushare_client = TushareClient()
  data_manager = DataManager()
  cache = CacheManager()
  settings = Settings()
  ```

**Abstract Base Classes:**
- `BaseAgent` in `/Users/mac/FAagents/fa-agents/backend/agents/base.py` defines agent interface
- Subclasses implement `run(self, state: Dict[str, Any]) -> Dict[str, Any]`

**CRUD Pattern:**
- Static method classes for database operations: `TaskCRUD`, `ReportCRUD`
- Located in `/Users/mac/FAagents/fa-agents/backend/models/crud.py`

## Configuration

**Pydantic Settings:**
- Environment-based configuration in `/Users/mac/FAagents/fa-agents/backend/core/config.py`
- Uses `pydantic-settings` with `.env` file support
- Default values provided for all settings
- Property methods for computed values: `watchlist_list`

**Environment Variables:**
- `database_url`, `redis_url`, `ollama_url`, `ollama_model`
- `tushare_token` for API authentication
- `watchlist` as comma-separated string

## Function Design

**Size Guidelines:**
- Functions generally 10-40 lines
- Complex logic split into helper methods (e.g., `_generate_views()`, `_summarize_conclusion()`)

**Parameter Patterns:**
- Use type hints for all parameters
- Optional parameters with defaults: `tracker: TokenTracker = None`
- Keyword arguments for clarity in data calls

**Return Patterns:**
- Consistent return of `Optional[Type]` for potentially missing data
- Dictionary returns for agent state updates
- Always include status field in state updates: `"status": "running"` or `"status": "completed"`

---

*Convention analysis: 2026-04-23*
