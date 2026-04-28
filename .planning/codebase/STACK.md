# Technology Stack

**Analysis Date:** 2026-04-23

## Languages

**Primary:**
- Python 3.11 - All backend code, agents, API, and data processing

**Secondary:**
- SQL - Database schema definitions and queries via SQLAlchemy
- Markdown - Report generation output format

## Runtime

**Environment:**
- Docker (Docker Compose 3.8)
- Python 3.11-slim (base image in `backend/Dockerfile`)

**Package Manager:**
- pip (bundled with Python 3.11)
- Lockfile: Not present (only `requirements.txt` with `>=` constraints)

## Frameworks

**Core:**
- FastAPI 0.110.0+ - Web framework, REST API endpoints (`backend/main.py`)
- Uvicorn 0.29.0+ (standard) - ASGI server, runs on port 8000
- Pydantic 2.5.0+ - Data validation and settings management
- Pydantic-Settings 2.2.0+ - Environment-based configuration (`backend/core/config.py`)

**AI / Agent Orchestration:**
- LangGraph 0.1.0+ - Multi-agent workflow orchestration (`backend/graph/builder.py`)
- LangChain 0.2.0+ - LLM framework foundation
- LangChain-Core 0.2.0+ - Core abstractions
- LangChain-Community 0.2.0+ - Community integrations
- LangChain-Ollama 0.1.0+ - Ollama integration (imported, though agents use raw HTTP via subprocess curl)

**Database:**
- SQLAlchemy 2.0.0+ - ORM for PostgreSQL (`backend/models/schemas.py`, `backend/models/crud.py`)
- Alembic 1.13.0+ - Database migrations (declared, no migration files detected)
- asyncpg 0.29.0+ - Async PostgreSQL driver

**Data Processing:**
- Pandas 2.1.0+ - Financial data manipulation (`backend/data/akshare_client.py`, `backend/data/tushare_client.py`)
- NumPy 1.26.0+ - Numerical operations

**Caching:**
- Redis 5.0.0+ - Redis client for caching layer (`backend/data/cache.py`)

## Key Dependencies

**Critical:**
- tiktoken 0.7.0+ - Token counting for LLM usage tracking (`backend/utils/token_tracker.py`)
- httpx 0.27.0+ - Async HTTP client (`backend/scripts/daily_task.py`)
- python-multipart 0.0.9+ - Form data parsing for FastAPI
- jinja2 3.1.0+ - Template engine (FastAPI dependency)
- python-dotenv 1.0.0+ - Environment file loading
- pytz 2024.1+ - Timezone handling

**Data Sources:**
- tushare 1.4.0+ - Chinese stock market data API (primary, token-gated)
- akshare 1.14.0+ - Chinese financial data API (fallback, no token required)

## Configuration

**Environment:**
- `.env` file in `backend/` (loaded by Pydantic-Settings)
- `.env.example` documents all required variables
- Key configs: `DATABASE_URL`, `REDIS_URL`, `OLLAMA_URL`, `OLLAMA_MODEL`, `TUSHARE_TOKEN`, `WATCHLIST`, `MAX_TOKENS_PER_TASK`, `TASK_TIMEOUT`

**Build:**
- `docker-compose.yml` - Multi-service orchestration (API, PostgreSQL, Redis)
- `backend/Dockerfile` - Python 3.11-slim with gcc and postgresql-client
- `backend/requirements.txt` - Python dependencies

## Platform Requirements

**Development:**
- Docker and Docker Compose
- Ollama running locally (or accessible at `OLLAMA_URL`)
- Optional: Tushare API token for premium data

**Production:**
- Docker Compose deployment
- PostgreSQL 16 (Alpine image)
- Redis 7 (Alpine image)
- Ollama LLM service (external, accessed via HTTP)
- Port 8000 exposed for API

## Infrastructure Services

**PostgreSQL 16** (`docker-compose.yml`)
- Container: `fa-agents-postgres`
- Default DB: `fa_agents`, user: `fauser`, password: `fapass`
- Init script: `scripts/init_db.sql` mounted at container startup
- Ports: `5432:5432`

**Redis 7** (`docker-compose.yml`)
- Container: `fa-agents-redis`
- Used for caching financial data, price data, news data
- Ports: `6379:6379`

**Qdrant** (commented out in `docker-compose.yml`)
- Vector database for V2 iteration (RAG), not currently enabled

---

*Stack analysis: 2026-04-23*
