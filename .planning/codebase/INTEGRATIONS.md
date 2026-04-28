# External Integrations

**Analysis Date:** 2026-04-23

## APIs & External Services

**LLM Service:**
- Ollama - Local LLM inference server
  - SDK/Client: No SDK used; agents call Ollama via raw `subprocess.run()` with `curl` (`backend/agents/base.py`)
  - Endpoint: `{OLLAMA_URL}/api/generate`
  - Default model: `gemma4:e4b` (configurable via `OLLAMA_MODEL`)
  - Request format: JSON payload with `model`, `prompt`, `stream: false`, `options.temperature: 0.3`
  - Timeout: 200 seconds per call
  - Note: `langchain-ollama` is in requirements but unused; direct HTTP via curl is the actual pattern

**Financial Data Sources:**
- Tushare - Chinese stock market data API (primary source)
  - SDK/Client: `tushare` Python package (`backend/data/tushare_client.py`)
  - Auth: `TUSHARE_TOKEN` env var required
  - Endpoints used: `stock_basic`, `daily`, `income`, `balancesheet`, `cashflow`, `fina_indicator`, `major_news`
  - Graceful degradation: returns `None` if token not configured

- Akshare - Chinese financial data API (fallback source)
  - SDK/Client: `akshare` Python package (`backend/data/akshare_client.py`)
  - Auth: None required (free, no token)
  - Endpoints used: `stock_individual_info_em`, `stock_zh_a_hist`, `stock_news_em`, `stock_financial_abstract`, `stock_zt_pool_em`, `stock_zt_pool_dtgc_em`
  - Data Manager (`backend/data/data_manager.py`) uses Akshare as the primary client; Tushare is secondary

## Data Storage

**Databases:**
- PostgreSQL 16 (Alpine)
  - Connection: `DATABASE_URL` env var
  - ORM: SQLAlchemy 2.0 with declarative base
  - Tables: `research_tasks`, `research_reports`
  - Client: `psycopg2` (via SQLAlchemy `create_engine`)

**Cache:**
- Redis 7 (Alpine)
  - Connection: `REDIS_URL` env var
  - Client: `redis.from_url()` (`backend/data/cache.py`)
  - TTL policies:
    - Financial data: 24 hours (`expire=86400`)
    - Price data: 1 hour (`expire=3600`)
    - News data: 2 hours (`expire=7200`)
    - Stock basic info: 7 days (`expire=86400 * 7`)

**File Storage:**
- Local filesystem only
  - Reports directory: `fa-reports` Docker volume mounted at `/app/reports`
  - No cloud file storage integration

## Authentication & Identity

**Auth Provider:** None
- No authentication or authorization layer detected
- FastAPI CORS middleware allows all origins (`allow_origins=["*"]`)
- No API keys, JWT, or session management
- Tushare token is the only credential-like configuration

## Monitoring & Observability

**Error Tracking:** None
- Custom exception hierarchy in `backend/core/exceptions.py`: `FAAgentsException`, `DataSourceException`, `AgentException`, `TokenBudgetExceeded`, `TaskTimeout`
- No Sentry, Datadog, or similar external monitoring

**Logs:**
- Python standard logging (configurable via `LOG_LEVEL` env var, default `INFO`)
- No structured logging or external log aggregation

## CI/CD & Deployment

**Hosting:** Docker Compose (local/self-hosted)
- No cloud platform deployment configuration detected
- No Kubernetes manifests, Terraform, or cloud-specific configs

**CI Pipeline:** None detected
- No GitHub Actions, GitLab CI, or other CI configuration files found

## Environment Configuration

**Required env vars:**
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `OLLAMA_URL` - Ollama service endpoint
- `OLLAMA_MODEL` - LLM model name
- `TUSHARE_TOKEN` - Tushare API token (optional but recommended)
- `LOG_LEVEL` - Logging level
- `WATCHLIST` - Comma-separated stock codes for daily tasks
- `MAX_TOKENS_PER_TASK` - Token budget ceiling per research task
- `TASK_TIMEOUT` - Task execution timeout in seconds

**Secrets location:**
- `.env` file in `backend/` (not committed, `.env.example` is the template)
- Docker Compose passes `TUSHARE_TOKEN` from host environment

## Webhooks & Callbacks

**Incoming:** None
- No webhook endpoints for external services

**Outgoing:** None
- No outbound webhooks or callbacks to external systems
- Future: README mentions "飞书推送集成" (Feishu/Lark push integration) as planned but not implemented

## Scheduled Tasks

**Daily Research Script:**
- `scripts/daily_task.py` - Async script that iterates `WATCHLIST` and POSTs to `/research/stock`
- Uses `httpx.AsyncClient` with 300-second timeout per stock
- Intended to be run via cron or scheduler (not configured in Docker Compose)

---

*Integration audit: 2026-04-23*
