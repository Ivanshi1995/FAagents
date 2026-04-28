# Architecture

**Analysis Date:** 2026-04-23

## Pattern Overview

**Overall:** Multi-Agent Orchestration with LangGraph

**Key Characteristics:**
- Sequential workflow execution to avoid concurrency conflicts
- State-driven architecture using TypedDict state management
- Agent-based decomposition with specialized roles
- API-first design with FastAPI
- Token-aware LLM invocation with budget tracking

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API Layer (FastAPI)                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                         │
│  │ /research   │  │ /tasks      │  │ /reports    │                         │
│  │ POST /stock │  │ GET /       │  │ GET /       │                         │
│  │ GET /result │  │ GET /{id}   │  │ GET /{id}   │                         │
│  └──────┬──────┘  └─────────────┘  └─────────────┘                         │
└─────────┼───────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          LangGraph Workflow Engine                          │
│                                                                             │
│   ┌─────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐     │
│   │ Router  │───▶│ Fundamental │───▶│  Sentiment  │───▶│  Strategist │     │
│   │  Agent  │    │    Agent    │    │    Agent    │    │    Agent    │     │
│   └─────────┘    └─────────────┘    └─────────────┘    └──────┬──────┘     │
│        │                                                      │            │
│        │              ┌────────────────────────────────────────┘            │
│        │              ▼                                                   │
│        │         ┌─────────────┐    ┌─────────────┐                       │
│        └────────▶│   Report    │───▶│    END      │                       │
│                  │  Generator  │    └─────────────┘                       │
│                  └─────────────┘                                          │
│                                                                             │
│   Shared State: ResearchState (TypedDict)                                   │
│   - task_id, stock_code, stock_name                                         │
│   - financial_data, price_data, news_data                                   │
│   - fundamental_analysis, sentiment_analysis                                │
│   - bull_view, bear_view, neutral_view, final_conclusion                    │
│   - token_usage, status, error                                              │
└─────────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Agent Layer                                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │  BaseAgent      │  │  RouterAgent    │  │FundamentalAgent │             │
│  │  (abstract)     │  │  - Initialize   │  │  - Financial    │             │
│  │  - _call_llm()  │  │  - Stock info   │  │  - Valuation    │             │
│  │  - Token track  │  │  - Price data   │  │  - Risk points  │             │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │
│  ┌─────────────────┐  ┌─────────────────┐                                  │
│  │  SentimentAgent │  │ StrategistAgent │                                  │
│  │  - News analysis│  │  - Bull view    │                                  │
│  │  - Sentiment    │  │  - Bear view    │                                  │
│  │  - Risk signals │  │  - Neutral view │                                  │
│  │                 │  │  - Conclusion   │                                  │
│  └─────────────────┘  └─────────────────┘                                  │
└─────────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Data Layer                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │  DataManager    │  │  AkshareClient  │  │ TushareClient   │             │
│  │  (facade)       │  │  (primary)      │  │  (fallback)     │             │
│  │  - get_financial│  │  - stock_zh     │  │  - pro_api      │             │
│  │  - get_news     │  │  - financial    │  │  - income       │             │
│  │  - get_price    │  │  - news_em      │  │  - balancesheet │             │
│  └────────┬────────┘  └────────┬────────┘  └─────────────────┘             │
│           │                    │                                           │
│           ▼                    ▼                                           │
│  ┌─────────────────┐  ┌─────────────────┐                                  │
│  │  CacheManager   │  │  Redis          │                                  │
│  │  (Redis wrapper)│  │  (cache store)  │                                  │
│  └─────────────────┘  └─────────────────┘                                  │
└─────────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Persistence Layer                                 │
│  ┌─────────────────┐  ┌─────────────────┐                                  │
│  │  TaskCRUD       │  │  ReportCRUD     │                                  │
│  │  - create_task  │  │  - create_report│                                  │
│  │  - update_status│  │  - get_report   │                                  │
│  │  - get_task     │  │  - list_reports │                                  │
│  └────────┬────────┘  └────────┬────────┘                                  │
│           │                    │                                           │
│           ▼                    ▼                                           │
│  ┌─────────────────────────────────────────┐                               │
│  │  PostgreSQL                             │                               │
│  │  - research_tasks table                 │                               │
│  │  - research_reports table               │                               │
│  └─────────────────────────────────────────┘                               │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Layers

**API Layer:**
- Purpose: HTTP interface for external clients
- Location: `/backend/api/`
- Contains: FastAPI routers (research, tasks, reports)
- Depends on: Graph builder, CRUD operations
- Used by: External clients, daily task script

**Graph Layer:**
- Purpose: LangGraph workflow orchestration
- Location: `/backend/graph/`
- Contains: StateGraph builder, node definitions, state types
- Depends on: Agent implementations, token tracker
- Used by: API layer research endpoints

**Agent Layer:**
- Purpose: LLM-powered analysis components
- Location: `/backend/agents/`
- Contains: BaseAgent (abstract), RouterAgent, FundamentalAgent, SentimentAgent, StrategistAgent
- Depends on: DataManager, TextProcessor, TokenTracker
- Used by: Graph nodes

**Data Layer:**
- Purpose: External data source abstraction
- Location: `/backend/data/`
- Contains: DataManager (facade), AkshareClient, TushareClient, CacheManager
- Depends on: Redis, Akshare SDK, Tushare SDK
- Used by: Agent layer

**Persistence Layer:**
- Purpose: Database operations
- Location: `/backend/models/`
- Contains: SQLAlchemy models, CRUD operations
- Depends on: PostgreSQL
- Used by: API layer for task/report management

**Utility Layer:**
- Purpose: Cross-cutting concerns
- Location: `/backend/utils/`, `/backend/core/`
- Contains: TokenTracker, TextProcessor, configuration, exceptions
- Used by: All layers

## Data Flow

**Stock Research Flow:**

1. **Request Initiation**
   - Client POSTs to `/research/stock` with stock_code
   - API creates task record in database
   - Initializes `ResearchState` with task metadata

2. **Graph Execution**
   - `build_research_graph()` creates compiled StateGraph
   - `graph.invoke(initial_state)` triggers sequential execution

3. **Node Execution (Sequential)**
   - **Router Node**: Validates stock code, fetches basic info and price data
   - **Fundamental Node**: Retrieves financial data, performs LLM analysis
   - **Sentiment Node**: Fetches news, performs sentiment analysis
   - **Strategist Node**: Generates bull/bear/neutral views, synthesizes conclusion
   - **Report Node**: Compiles final markdown report

4. **State Updates**
   - Each node returns partial state updates
   - LangGraph merges updates into shared state
   - TokenTracker monitors cumulative LLM usage

5. **Persistence**
   - Final state saved to database via CRUD operations
   - Report stored in `research_reports` table
   - Task status updated to "completed" or "failed"

6. **Response**
   - API returns task_id and status
   - Client can poll `/research/result/{task_id}` for results

## Multi-Agent Orchestration

**LangGraph Workflow:**

```python
# From /backend/graph/builder.py
workflow = StateGraph(ResearchState)

# Sequential execution chain
workflow.add_edge("router", "fundamental")
workflow.add_edge("fundamental", "sentiment")
workflow.add_edge("sentiment", "strategist")
workflow.add_edge("strategist", "report")
workflow.add_edge("report", END)
```

**Design Rationale:**
- Sequential execution prevents race conditions in state updates
- Each agent has clear input/output contract via state fields
- Error handling at graph level with fallback to failed status

**Agent Responsibilities:**

| Agent | Input State | Output State | LLM Calls |
|-------|-------------|--------------|-----------|
| Router | stock_code, stock_name | task_id, stock_name, price_data | 0 |
| Fundamental | stock_code | financial_data, fundamental_analysis | 1 |
| Sentiment | stock_code | news_data, market_sentiment, sentiment_analysis | 1 |
| Strategist | fundamental_analysis, sentiment_analysis | bull_view, bear_view, neutral_view, final_conclusion, risk_level | 2 |

## Key Abstractions

**BaseAgent:**
- Purpose: Abstract base for all agents
- Location: `/backend/agents/base.py`
- Pattern: Template method with `_call_llm()` hook
- Key methods:
  - `_call_llm(system_prompt, user_prompt, max_tokens)` - Ollama integration
  - `run(state)` - Abstract method for state transformation

**ResearchState:**
- Purpose: TypedDict defining workflow state schema
- Location: `/backend/graph/state.py`
- Pattern: Immutable state updates via dict merging
- Fields: 16 typed fields covering task metadata, raw data, analysis results, outputs

**TokenTracker:**
- Purpose: Budget-aware LLM invocation tracking
- Location: `/backend/utils/token_tracker.py`
- Pattern: Context manager pattern (passed through agent chain)
- Features: tiktoken-based counting, budget enforcement, usage reporting

**DataManager:**
- Purpose: Unified data access facade
- Location: `/backend/data/data_manager.py`
- Pattern: Facade over multiple data clients
- Methods: `get_stock_basic()`, `get_daily_price()`, `get_financial_data()`, `get_news()`, `get_market_sentiment()`

**TextProcessor:**
- Purpose: Token optimization utilities
- Location: `/backend/utils/text_processor.py`
- Pattern: Static utility methods
- Methods: `clean_text()`, `compress_financial_data()`, `truncate_text()`, `format_prompt()`

## Entry Points

**Main Application:**
- Location: `/backend/main.py`
- Triggers: Uvicorn server startup
- Responsibilities: FastAPI app initialization, middleware setup, router registration

**Research Endpoint:**
- Location: `/backend/api/research.py`
- Triggers: HTTP POST to `/research/stock`
- Responsibilities: Request validation, graph execution, result persistence

**Daily Task Script:**
- Location: `/scripts/daily_task.py`
- Triggers: Scheduled execution (cron)
- Responsibilities: Batch processing of watchlist stocks

## Error Handling

**Strategy:** Exception propagation with state-based error capture

**Patterns:**
- Agent methods return error indicators in state updates
- Graph execution wrapped in try/except at API layer
- Database status field tracks "pending", "running", "completed", "failed"
- Error messages stored in `error` state field and `error_message` database column

**Exception Hierarchy:**
- `FAAgentsException` (base)
  - `DataSourceException` - Data fetching failures
  - `AgentException` - Agent execution errors
  - `TokenBudgetExceeded` - Token limit reached
  - `TaskTimeout` - Execution timeout

## Cross-Cutting Concerns

**Logging:** Python standard logging (configured via `LOG_LEVEL` env var)

**Validation:** Pydantic models for API request/response validation

**Authentication:** Not implemented in MVP (CORS allows all origins)

**Token Management:** Centralized via TokenTracker passed through agent chain

**Caching:** Redis-backed with domain-specific expiration policies:
- Financial data: 24 hours
- Price data: 1 hour
- News data: 2 hours

---

*Architecture analysis: 2026-04-23*
