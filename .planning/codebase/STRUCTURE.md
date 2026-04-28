# Codebase Structure

**Analysis Date:** 2026-04-23

## Directory Layout

```
fa-agents/
├── docker-compose.yml          # Docker orchestration (PostgreSQL, Redis, API)
├── README.md                   # Project documentation
├── scripts/
│   └── daily_task.py           # Scheduled batch research script
├── notebooks/                  # Data exploration (empty)
└── backend/                    # FastAPI application
    ├── main.py                 # Application entry point
    ├── requirements.txt        # Python dependencies
    ├── Dockerfile              # Container build (if exists)
    │
    ├── api/                    # HTTP API layer
    │   ├── __init__.py
    │   ├── research.py         # Research endpoints (POST /stock, GET /result)
    │   ├── tasks.py            # Task management (GET /tasks)
    │   └── reports.py          # Report retrieval (GET /reports)
    │
    ├── agents/                 # LLM agent implementations
    │   ├── __init__.py
    │   ├── base.py             # BaseAgent abstract class
    │   ├── router.py           # RouterAgent - task initialization
    │   ├── fundamental.py      # FundamentalAgent - financial analysis
    │   ├── sentiment.py        # SentimentAgent - news & sentiment
    │   └── strategist.py       # StrategistAgent - multi-view synthesis
    │
    ├── graph/                  # LangGraph workflow
    │   ├── __init__.py
    │   ├── builder.py          # StateGraph construction
    │   ├── nodes.py            # Node factory functions
    │   └── state.py            # ResearchState TypedDict
    │
    ├── data/                   # Data access layer
    │   ├── __init__.py
    │   ├── data_manager.py     # DataManager facade
    │   ├── akshare_client.py   # Akshare data client (primary)
    │   ├── tushare_client.py   # Tushare data client (fallback)
    │   └── cache.py            # Redis cache manager
    │
    ├── models/                 # Database models and CRUD
    │   ├── __init__.py
    │   ├── schemas.py          # SQLAlchemy models (ResearchTask, ResearchReport)
    │   └── crud.py             # CRUD operations (TaskCRUD, ReportCRUD)
    │
    ├── report/                 # Report generation
    │   ├── __init__.py
    │   └── generator.py        # ReportGenerator - Markdown output
    │
    ├── rag/                    # RAG module (placeholder for V2)
    │   └── __init__.py
    │
    ├── utils/                  # Utility functions
    │   ├── __init__.py
    │   ├── token_tracker.py    # TokenTracker - LLM usage tracking
    │   └── text_processor.py   # TextProcessor - token optimization
    │
    └── core/                   # Core configuration
        ├── __init__.py
        ├── config.py           # Settings (Pydantic)
        └── exceptions.py       # Custom exceptions
```

## Directory Purposes

**`api/`:**
- Purpose: FastAPI route handlers
- Contains: APIRouter instances for each domain
- Key files: `research.py` (main workflow), `tasks.py`, `reports.py`

**`agents/`:**
- Purpose: LLM-powered analysis components
- Contains: Agent classes inheriting from BaseAgent
- Key files: `base.py` (abstract), `router.py`, `fundamental.py`, `sentiment.py`, `strategist.py`

**`graph/`:**
- Purpose: LangGraph workflow definition
- Contains: StateGraph builder, node definitions, state types
- Key files: `builder.py` (workflow assembly), `state.py` (type definitions)

**`data/`:**
- Purpose: External data source integration
- Contains: Data clients for Akshare/Tushare, caching layer
- Key files: `data_manager.py` (facade), `akshare_client.py` (primary source)

**`models/`:**
- Purpose: Database schema and operations
- Contains: SQLAlchemy models and CRUD classes
- Key files: `schemas.py` (table definitions), `crud.py` (data access)

**`report/`:**
- Purpose: Output formatting
- Contains: Report generation logic
- Key files: `generator.py` (Markdown template)

**`rag/`:**
- Purpose: Retrieval-Augmented Generation (V2 placeholder)
- Contains: Empty module for future vector search integration

**`utils/`:**
- Purpose: Cross-cutting utilities
- Contains: Token tracking, text processing
- Key files: `token_tracker.py`, `text_processor.py`

**`core/`:**
- Purpose: Application configuration
- Contains: Settings, exceptions
- Key files: `config.py` (environment-based config)

## Key File Locations

**Entry Points:**
- `/backend/main.py` - FastAPI application entry point
- `/scripts/daily_task.py` - Batch processing script

**Configuration:**
- `/backend/core/config.py` - Pydantic Settings (env vars)
- `/docker-compose.yml` - Infrastructure orchestration

**Core Logic:**
- `/backend/graph/builder.py` - LangGraph workflow assembly
- `/backend/agents/base.py` - Agent base class with LLM integration
- `/backend/data/data_manager.py` - Unified data access

**Database:**
- `/backend/models/schemas.py` - SQLAlchemy table definitions
- `/backend/models/crud.py` - Database operations

**Testing:**
- Not detected in current codebase

## Naming Conventions

**Files:**
- Modules: `snake_case.py` (e.g., `token_tracker.py`)
- Classes: `PascalCase` (e.g., `TokenTracker`)
- Functions: `snake_case` (e.g., `get_financial_data`)

**Directories:**
- All lowercase, singular nouns (e.g., `agent/`, `graph/`, `util/`)

**Database Tables:**
- Snake case, plural: `research_tasks`, `research_reports`

**Environment Variables:**
- Upper snake case: `DATABASE_URL`, `OLLAMA_MODEL`, `MAX_TOKENS_PER_TASK`

## Where to Add New Code

**New Agent:**
- Implementation: `/backend/agents/{agent_name}.py`
- Inherit from `BaseAgent` in `/backend/agents/base.py`
- Register node in `/backend/graph/nodes.py`
- Add to workflow in `/backend/graph/builder.py`

**New API Endpoint:**
- Add to appropriate router in `/backend/api/`
- Or create new router file and register in `/backend/main.py`

**New Data Source:**
- Add client class in `/backend/data/{source}_client.py`
- Integrate in `/backend/data/data_manager.py`

**New Database Table:**
- Add model in `/backend/models/schemas.py`
- Add CRUD class in `/backend/models/crud.py`

**New Utility:**
- Add module in `/backend/utils/`
- Import in consuming modules

## Special Directories

**`venv/`:**
- Purpose: Python virtual environment
- Generated: Yes (by pip/virtualenv)
- Committed: No (in .gitignore)

**`rag/`:**
- Purpose: Reserved for vector search/RAG functionality
- Generated: No
- Committed: Yes (empty placeholder)
- Note: Qdrant container commented out in docker-compose.yml

**`notebooks/`:**
- Purpose: Jupyter notebooks for data exploration
- Generated: No
- Committed: Yes (empty)

---

*Structure analysis: 2026-04-23*
