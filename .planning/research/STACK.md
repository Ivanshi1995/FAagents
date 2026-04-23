# Stack Research: Financial Research Analysis System

**Project:** FA Agents — A-share Stock Research Multi-Agent System
**Researched:** 2026-04-23
**Confidence:** HIGH for core stack, MEDIUM for specific model recommendations

---

## Executive Summary

1. **FastAPI 0.136.x** is the clear choice for the backend framework. It has first-class async support, automatic OpenAPI docs, and integrates cleanly with LangGraph's async patterns. No reason to switch from the current stack. (HIGH confidence)

2. **LangGraph 1.1.x** is the dominant agent orchestration framework in 2025. Its state management, checkpointing (Postgres/Redis), and subgraph patterns are purpose-built for multi-agent financial analysis workflows. The 1.x release stabilized the API significantly. (HIGH confidence)

3. **Ollama + Cloud API dual mode** is the right architecture. Use `langchain-ollama` for local models and `langchain-openai` (or direct HTTPX calls) for cloud APIs. A unified LLM provider abstraction layer is critical for switching between local (cost) and cloud (quality) modes. (HIGH confidence)

4. **Akshare + Tushare** remains the standard for China A-share data. Akshare is free and comprehensive; Tushare Pro has higher data quality but requires paid tiers for real-time data. Implement a unified data adapter with automatic fallback. (HIGH confidence)

5. **PostgreSQL + Redis** is the right data layer. Postgres via `asyncpg` + SQLAlchemy 2.0 for persistence; Redis for caching financial data and task status. LangGraph's `PostgresSaver` and `RedisSaver` checkpointers integrate directly. (HIGH confidence)

6. **Markdown → HTML → PDF** is the pragmatic v1→v2 pipeline. Use `markdown2` or `jinja2` for HTML templating in v1; upgrade to `WeasyPrint` or `Playwright` for PDF generation in v2. Avoid premature PDF complexity. (MEDIUM confidence)

7. **Streamlit or minimal React** for v1 frontend. Streamlit is fastest for a single developer; a simple React + Vite app is more flexible if v2 SaaS is certain. (MEDIUM confidence)

---

## 1. Backend Framework

### Recommendation: FastAPI 0.136.x

| Aspect | Rationale |
|--------|-----------|
| **Version** | `fastapi>=0.136.0` (latest stable as of April 2026) |
| **Why FastAPI** | Native async/await support is essential for LLM I/O-bound workloads. Automatic OpenAPI/Swagger generation reduces API documentation overhead. Pydantic v2 integration provides robust request/response validation. |
| **Why not Django** | Django's ORM and request model are sync-first. While Django 4+ has async views, the ecosystem (admin, forms, middleware) remains sync. For an LLM-heavy API service, FastAPI's async-native design wins. |
| **Why not Flask** | Flask requires extensions for async, OpenAPI, and validation. FastAPI provides these batteries-included with better performance. |
| **Lifespan pattern** | Use `asynccontextmanager` lifespan for startup/shutdown (DB connections, Redis pool, Ollama health check). This is the modern replacement for `@app.on_event`. |
| **Background tasks** | Use `BackgroundTasks` for non-critical post-processing (e.g., logging report generation metrics). For long-running research tasks, use a proper task queue (see Section 4). |

**Key dependencies:**
```
fastapi>=0.136.0
uvicorn[standard]>=0.46.0
pydantic>=2.13.0
pydantic-settings>=2.14.0
```

**Confidence: HIGH** — FastAPI is the de facto standard for Python API services in 2025. The project already uses it successfully.

---

## 2. LLM Integration

### Recommendation: Unified Provider Abstraction with Dual Mode

| Mode | Technology | When to Use |
|------|------------|-------------|
| **Local** | Ollama + `langchain-ollama>=1.1.0` | Development, cost-sensitive production, data privacy requirements |
| **Cloud** | Direct OpenAI/DeepSeek API via `httpx` or `langchain-openai>=1.2.0` | Production quality, complex reasoning tasks |

**Architecture pattern:**
```python
# Unified interface — all agents call this
class LLMProvider:
    async def generate(self, messages: list, config: GenerationConfig) -> str: ...
    async def stream(self, messages: list, config: GenerationConfig) -> AsyncIterator[str]: ...

# Implementations
class OllamaProvider(LLMProvider): ...
class OpenAIProvider(LLMProvider): ...
class DeepSeekProvider(LLMProvider): ...
```

**Why this pattern:**
- Agents should not know which LLM backend they are calling
- Enables A/B testing between local and cloud models
- Allows per-agent model selection (e.g., sentiment analysis on cheap local model, strategist on cloud model)
- Configuration via `pydantic-settings` with env vars

**Model recommendations for A-share analysis:**

| Use Case | Local (Ollama) | Cloud | Notes |
|----------|---------------|-------|-------|
| Data extraction/structuring | `qwen2.5:14b` or `qwen2.5:32b` | GPT-4o-mini | Structured output needs reliability |
| Sentiment analysis | `qwen2.5:14b` | DeepSeek-V3 | Chinese text understanding is critical |
| Fundamental reasoning | `qwen2.5:32b` or `deepseek-r1:32b` | GPT-4o / DeepSeek-R1 | Complex financial reasoning |
| Report generation | `qwen2.5:32b` | GPT-4o / Claude 3.5 Sonnet | Long-context, coherent writing |

**Why Qwen for local:** Alibaba's Qwen series has the best Chinese language capability among open models. Qwen 2.5 (released late 2024) significantly improved reasoning. For A-share analysis where Chinese financial reports and news are primary inputs, this matters more than raw English benchmark scores.

**Token tracking:** Continue using `tiktoken>=0.7.0` for OpenAI models. For local models, track via Ollama's response metadata or estimate with tiktoken as approximation.

**Key dependencies:**
```
langchain-ollama>=1.1.0
langchain-openai>=1.2.0
httpx>=0.28.0
tiktoken>=0.7.0
```

**Confidence: HIGH** for architecture pattern, **MEDIUM** for specific model recommendations (model landscape evolves monthly).

---

## 3. Agent Orchestration

### Recommendation: LangGraph 1.1.x with Postgres Checkpointing

| Aspect | Rationale |
|--------|-----------|
| **Version** | `langgraph>=1.1.0` (1.1.9 latest as of April 2026) |
| **Why LangGraph** | Purpose-built for stateful, multi-step agent workflows. Subgraphs enable clean multi-agent separation. Checkpointing provides durability and human-in-the-loop capability. Streaming supports real-time progress updates. |
| **Why not raw LangChain** | LangChain's `AgentExecutor` is too rigid for complex multi-agent flows. LangGraph's graph-based approach (nodes + edges) maps naturally to research pipelines (data → analysis → synthesis → report). |
| **Why not CrewAI/AutoGen** | CrewAI (2024) is higher-level but less flexible for custom state schemas. AutoGen (Microsoft) has stronger group chat patterns but weaker persistence. LangGraph has the largest ecosystem and best documentation for Python agent builders. |

**Key patterns for financial research:**

1. **Subgraph per agent domain:**
   - `fundamental_graph` — financial data analysis
   - `sentiment_graph` — news and social sentiment
   - `strategist_graph` — synthesis and debate
   Each subgraph has its own state schema, compiled into the parent research graph.

2. **State schema design:**
   ```python
   class ResearchState(TypedDict):
       stock_code: str
       fundamental_data: dict | None
       sentiment_data: dict | None
       debate_results: list | None
       report_markdown: str | None
       errors: list[str]
   ```

3. **Persistence strategy:**
   - **Development:** `InMemorySaver` (simple, no setup)
   - **Production:** `AsyncPostgresSaver` (durability, recovery, inspectability)
   - Thread ID = `research_task_id` for traceability

4. **Human-in-the-loop (v2):**
   Use `interrupt()` for analyst review gates before final report generation. This is a LangGraph 1.x feature that replaces the older `ConditionalEdge` hack for pausing.

**Key dependencies:**
```
langgraph>=1.1.0
langgraph-checkpoint-postgres>=3.0.0
langchain-core>=0.3.0
```

**Confidence: HIGH** — LangGraph is the dominant framework for this use case. The 1.x API is stable and well-documented.

---

## 4. Data Layer

### 4.1 Financial Data Sources

| Source | Type | Cost | Data Quality | Best For |
|--------|------|------|--------------|----------|
| **Akshare** | Free OSS | Free | Good | Historical data, broad coverage, quick prototyping |
| **Tushare Pro** | Commercial API | Freemium (paid for real-time) | Excellent | Real-time quotes, institutional data, standardized fields |
| **Backup pattern** | Both | — | — | Akshare primary, Tushare fallback for missing/invalid data |

**Unified data adapter pattern:**
```python
class StockDataProvider(ABC):
    async def get_financial_statements(self, stock_code: str) -> FinancialStatements: ...
    async def get_daily_prices(self, stock_code: str, start: date, end: date) -> DataFrame: ...
    async def get_news(self, stock_code: str, days: int) -> list[NewsItem]: ...

class AkshareProvider(StockDataProvider): ...
class TushareProvider(StockDataProvider): ...
class FallbackProvider(StockDataProvider):
    # Tries Akshare first, falls back to Tushare
```

**Why this matters:** Akshare is free but occasionally has data gaps or API changes. Tushare is more reliable but requires a token and paid tiers for advanced data. A fallback provider ensures research tasks don't fail due to single-source data issues.

**Caching strategy:**
- Financial statements: Cache 24 hours (quarterly data doesn't change intraday)
- Price data: Cache 1 hour for historical, no cache for real-time
- News: Cache 15 minutes
- Use Redis with TTL, key pattern: `fa:stock:{code}:financials:v1`

### 4.2 Database

| Technology | Version | Purpose |
|------------|---------|---------|
| **PostgreSQL** | 15+ | Persistent storage for research tasks, reports, agent state checkpoints |
| **asyncpg** | 0.31.0 | Async PostgreSQL driver (faster than psycopg2 for async workloads) |
| **SQLAlchemy** | 2.0+ | ORM/query builder. Use 2.0 style with `select()` and async sessions |
| **Alembic** | 1.18.x | Database migrations |

**Schema design principles:**
- `research_tasks` — task metadata, status, timestamps
- `research_reports` — generated reports (Markdown content, stock code, created_at)
- `agent_checkpoints` — managed by LangGraph's PostgresSaver (don't touch directly)
- `data_cache` — optional explicit cache table for expensive computed data

**Why not SQLModel:** SQLModel 0.0.38 is still pre-1.0 and has compatibility friction with SQLAlchemy 2.0. Use SQLAlchemy 2.0 declarative models directly for production stability.

### 4.3 Caching & Task Queue

| Technology | Version | Purpose |
|------------|---------|---------|
| **Redis** | 7.x | Financial data cache, task status pub/sub, rate limiting |
| **redis-py** | 5.0+ | Python client with async support |

**Task queue (for v1, keep it simple):**
For v1, use FastAPI `BackgroundTasks` for research job execution with Redis storing job status. For v2 (batch daily reports), upgrade to `arq` (Redis-based, async-native) or `celery` (more mature, heavier).

**Why not Celery for v1:** Celery adds operational complexity (worker processes, result backends, monitoring). A single BackgroundTasks approach with Redis status tracking is sufficient for single-stock analysis. Re-evaluate when batch processing becomes a requirement.

**Key dependencies:**
```
akshare>=1.18.0
tushare>=1.4.0
pandas>=2.1.0
numpy>=1.26.0
sqlalchemy>=2.0.0
asyncpg>=0.31.0
alembic>=1.18.0
redis>=5.0.0
```

**Confidence: HIGH** for data source recommendations, **HIGH** for database stack, **MEDIUM** for task queue (v1 simple approach is right, v2 needs re-evaluation).

---

## 5. Report Generation

### v1: Markdown (Current)

Continue with Markdown output using Jinja2 templating. This is the right choice for v1:
- Fast to iterate on report structure
- Easy to version control template changes
- Readable in any text editor or GitHub
- No complex dependencies

```
jinja2>=3.1.0
markdown2>=2.5.0  # Optional: for HTML preview
```

### v2: PDF Generation

For professional PDF reports with charts and styling:

| Option | Pros | Cons | Recommendation |
|--------|------|------|----------------|
| **WeasyPrint** | Pure Python, good CSS support, no browser dependency | Complex system deps (GTK, Pango), slower | Best for simple styled reports |
| **Playwright** | Full browser engine, perfect rendering, supports complex charts | Heavy dependency (Chromium), slower | Best for chart-heavy reports |
| **md2pdf** | Simple wrapper around WeasyPrint | Less control, limited customization | Not recommended for production |

**Recommendation for v2:** Use **Playwright** (1.58.0) with an HTML template that includes:
- Tailwind CSS or inline styles for professional formatting
- ECharts or Plotly for financial charts (candlestick, P/E history, etc.)
- Page breaks and headers/footers via `@page` CSS

Workflow: Markdown → Jinja2 HTML template → Playwright PDF render

**Why Playwright over WeasyPrint:** Financial reports need interactive charts (candlesticks, trend lines). Rendering these with a real browser engine is more reliable than CSS-based chart libraries. The operational overhead of Chromium is acceptable for a v2 SaaS product.

**Key dependencies (v2):**
```
playwright>=1.58.0
# Plus Node.js install: playwright install chromium
```

**Confidence: HIGH** for v1 Markdown approach, **MEDIUM** for v2 PDF tool selection (both are viable; Playwright is more future-proof for chart-heavy reports).

---

## 6. Frontend (v1 Minimal)

### Recommendation: Streamlit for v1, React for v2

| Option | Setup Time | Flexibility | Best For |
|--------|-----------|-------------|----------|
| **Streamlit** | 1 hour | Low | Internal tools, rapid prototyping, single developer |
| **React + Vite** | 1 day | High | Production SaaS, custom UX, team development |
| **Gradio** | 30 min | Low | ML demo interfaces, not suitable for research workflows |

**For v1 (current milestone):** Streamlit is the pragmatic choice. A single developer can build a functional input form (stock code) + report viewer in an afternoon. The existing FastAPI backend serves as the API layer.

**Streamlit app structure:**
```python
# pages/1_research.py
import streamlit as st

st.title("FA Agents — 个股投研分析")
stock_code = st.text_input("股票代码", "000001.SZ")
if st.button("开始分析"):
    with st.spinner("分析中..."):
        response = httpx.post(f"{API_URL}/research/stock", json={"stock_code": stock_code})
        report = response.json()["report_markdown"]
    st.markdown(report)
```

**For v2 (SaaS):** Migrate to React + Vite + Tailwind. A proper SPA enables:
- Real-time report streaming via WebSocket
- Historical report browsing
- User authentication and watchlists
- Mobile-responsive design

**Why not Gradio:** Gradio is designed for ML model demos (upload image, get prediction). Its chat interface doesn't map well to multi-step research workflows with structured report output.

**Key dependencies (v1):**
```
streamlit>=1.56.0
```

**Confidence: HIGH** for v1 Streamlit recommendation, **HIGH** for v2 React migration path.

---

## 7. What NOT to Use

| Technology | Why Avoid | What to Use Instead |
|------------|-----------|---------------------|
| **Django** | Sync-first, heavy ORM, admin overhead not needed | FastAPI |
| **Celery (v1)** | Operational complexity exceeds benefit for single-stock tasks | FastAPI BackgroundTasks + Redis |
| **CrewAI** | Higher-level abstraction, less control over state and checkpointing | LangGraph |
| **AutoGen** | Group chat pattern not ideal for structured research pipelines | LangGraph |
| **SQLModel (production)** | Pre-1.0, SQLAlchemy 2.0 compatibility issues | SQLAlchemy 2.0 directly |
| **Gradio (frontend)** | Designed for ML demos, poor fit for research report workflows | Streamlit (v1) or React (v2) |
| **WeasyPrint (v2 chart-heavy)** | CSS-based charts are limited and fragile | Playwright for chart-heavy reports |
| **Raw REST calls to Ollama** | No retry logic, no token counting, no structured output | `langchain-ollama` with unified provider |
| **SQLite (production)** | No concurrent write support, checkpoint durability issues | PostgreSQL |
| **Synchronous LangChain calls** | Blocks the event loop, poor throughput | `ainvoke`, `astream` throughout |

---

## Confidence Summary

| Recommendation | Confidence | Reasoning |
|----------------|------------|-----------|
| FastAPI 0.136.x | HIGH | De facto standard, project already uses it successfully |
| LangGraph 1.1.x | HIGH | Dominant framework, purpose-built for this use case, stable 1.x API |
| Ollama + Cloud dual mode | HIGH | Industry standard pattern, validated by project constraints |
| Qwen for local Chinese LLM | MEDIUM | Best open Chinese model, but landscape evolves monthly |
| Akshare + Tushare | HIGH | Standard stack for China A-share data |
| PostgreSQL + Redis | HIGH | Battle-tested, LangGraph-native checkpointers available |
| Markdown v1 / Playwright v2 | HIGH / MEDIUM | Markdown is proven; Playwright is best for charts but heavier |
| Streamlit v1 | HIGH | Right tool for single-dev rapid prototyping |
| SQLAlchemy 2.0 over SQLModel | HIGH | Production stability over convenience |
| BackgroundTasks over Celery (v1) | HIGH | YAGNI — add Celery only when batch processing demands it |

---

## Recommended requirements.txt (Updated)

```
# Web framework
fastapi>=0.136.0
uvicorn[standard]>=0.46.0
pydantic>=2.13.0
pydantic-settings>=2.14.0

# LangChain ecosystem
langchain-core>=0.3.0
langgraph>=1.1.0
langgraph-checkpoint-postgres>=3.0.0
langchain-ollama>=1.1.0
langchain-openai>=1.2.0

# Database
sqlalchemy>=2.0.0
asyncpg>=0.31.0
alembic>=1.18.0

# Cache
redis>=5.0.0

# Data sources
tushare>=1.4.0
akshare>=1.18.0

# Data processing
pandas>=2.1.0
numpy>=1.26.0

# HTTP client
httpx>=0.28.0

# Utilities
python-multipart>=0.0.9
jinja2>=3.1.0
python-dotenv>=1.0.0

# Token tracking
tiktoken>=0.7.0

# Timezone
pytz>=2024.1

# Frontend (v1)
streamlit>=1.56.0

# Report generation (v2)
# playwright>=1.58.0  # Uncomment for v2 PDF generation
```

---

## Sources

- LangGraph Documentation (Context7): State management, checkpointing, subgraphs, streaming
- FastAPI Documentation (Context7): Lifespan, background tasks, websockets, SQLModel patterns
- LangChain Documentation (Context7): Ollama integration, local model patterns
- PyPI API: Version verification for all packages (verified April 2026)
- Project files: `/Users/mac/FAagents/fa-agents/backend/requirements.txt` (current dependencies)
- Project context: `/Users/mac/FAagents/.planning/PROJECT.md` (v1/v2 scope)
