# Codebase Concerns

**Analysis Date:** 2026-04-23

## Tech Debt

### Subprocess-based LLM Calls
- **Issue:** Uses `subprocess.run()` with `curl` to call Ollama API instead of proper HTTP client
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/base.py` (lines 44-54)
- **Impact:** Security risk, no connection pooling, harder error handling, platform-dependent
- **Fix approach:** Replace with `httpx` or `aiohttp` async client; use `langchain-ollama` properly

### Synchronous Database Operations in Async Context
- **Issue:** CRUD operations use synchronous SQLAlchemy in FastAPI async endpoints
- **Files:** `/Users/mac/FAagents/fa-agents/backend/models/crud.py` (all methods)
- **Impact:** Blocks event loop, degrades concurrency performance
- **Fix approach:** Use `AsyncSession` from `sqlalchemy.ext.asyncio` or run sync ops in thread pool

### Global Singleton Pattern for State
- **Issue:** Multiple global singletons (`data_manager`, `cache`, `tushare_client`, `akshare_client`)
- **Files:** `/Users/mac/FAagents/fa-agents/backend/data/data_manager.py`, `/Users/mac/FAagents/fa-agents/backend/data/cache.py`
- **Impact:** Hard to test, prevents parallel testing, state leakage between requests
- **Fix approach:** Use FastAPI dependency injection with `Depends()`

### No Database Connection Pooling Configuration
- **Issue:** SQLAlchemy engine created with default settings, no pool size configuration
- **Files:** `/Users/mac/FAagents/fa-agents/backend/models/schemas.py` (line 9)
- **Impact:** Potential connection exhaustion under load
- **Fix approach:** Add `pool_size`, `max_overflow`, `pool_pre_ping` to engine config

## Security Considerations

### Permissive CORS Configuration
- **Risk:** CORS allows all origins (`["*"]`) with credentials enabled
- **Files:** `/Users/mac/FAagents/fa-agents/backend/main.py` (lines 16-22)
- **Current mitigation:** None
- **Recommendations:** Restrict to specific origins in production; move to environment config

### No Input Validation on Stock Codes
- **Risk:** Stock code parameter passed directly to external APIs without validation
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/router.py`, `/Users/mac/FAagents/fa-agents/backend/api/research.py`
- **Current mitigation:** None
- **Recommendations:** Add regex validation for stock code format (e.g., `^\d{6}\.(SH|SZ)$`)

### Hardcoded Default Credentials in Config
- **Risk:** Default database password visible in source code
- **Files:** `/Users/mac/FAagents/fa-agents/backend/core/config.py` (line 7)
- **Current mitigation:** Can be overridden via environment
- **Recommendations:** Remove defaults, require explicit configuration

### No Rate Limiting
- **Risk:** API endpoints vulnerable to abuse
- **Files:** All API routes in `/Users/mac/FAagents/fa-agents/backend/api/`
- **Current mitigation:** None
- **Recommendations:** Add `slowapi` or FastAPI-limiter with Redis backend

### Subprocess Command Injection Risk
- **Risk:** LLM payload serialized to JSON and passed to shell via curl
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/base.py` (lines 45-50)
- **Current mitigation:** Uses `json.dumps()` which escapes properly
- **Recommendations:** Eliminate subprocess approach entirely

## Performance Bottlenecks

### Synchronous LLM Calls Block Graph Execution
- **Problem:** Agent `_call_llm()` is synchronous, blocking entire workflow
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/base.py`
- **Cause:** Subprocess-based implementation
- **Improvement path:** Make async, use `asyncio.create_subprocess_exec` or HTTP client

### No Request-level Caching
- **Problem:** Same stock researched multiple times makes duplicate LLM calls
- **Files:** `/Users/mac/FAagents/fa-agents/backend/api/research.py`
- **Cause:** No deduplication logic
- **Improvement path:** Add request deduplication with in-progress task tracking

### Large DataFrame Conversions
- **Problem:** Price data converted to dict and back without need
- **Files:** `/Users/mac/FAagents/fa-agents/backend/data/tushare_client.py` (lines 89, 160)
- **Cause:** Cache stores dict format, forces reconversion
- **Improvement path:** Use parquet or pickle for DataFrame caching

### Token Counting Overhead
- **Problem:** tiktoken encoding initialized per tracker instance
- **Files:** `/Users/mac/FAagents/fa-agents/backend/utils/token_tracker.py` (line 18)
- **Cause:** New encoder per request
- **Improvement path:** Use singleton encoder or cache at module level

## Fragile Areas

### LLM Response Parsing
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/strategist.py` (lines 71-88)
- **Why fragile:** String-based parsing of structured views; relies on specific keywords in Chinese
- **Safe modification:** Add structured output format (JSON mode) or Pydantic parsing
- **Test coverage:** No unit tests for parsing logic

### Stock Name Resolution
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/router.py` (lines 8-20, 39-46)
- **Why fragile:** Hardcoded mapping table with only 10 stocks; falls back to code as name
- **Safe modification:** Add API-based name resolution with caching
- **Test coverage:** No tests for name resolution edge cases

### Data Source Failover
- **Files:** `/Users/mac/FAagents/fa-agents/backend/data/data_manager.py`
- **Why fragile:** Only uses Akshare; Tushare client exists but not integrated into failover
- **Safe modification:** Implement proper fallback chain with health checks
- **Test coverage:** No integration tests for data source failures

### Redis Connection Without Retry
- **Files:** `/Users/mac/FAagents/fa-agents/backend/data/cache.py` (line 13)
- **Why fragile:** Connection failure on startup crashes app; no reconnection logic
- **Safe modification:** Add connection retry with exponential backoff
- **Test coverage:** No tests for Redis unavailability

## Missing Critical Features

### Authentication/Authorization
- **Problem:** No auth on any endpoint
- **Blocks:** Multi-user deployment, access control
- **Priority:** High

### Request ID Tracking
- **Problem:** No correlation ID for tracing requests through agents
- **Blocks:** Debugging production issues, log correlation
- **Priority:** Medium

### Structured Logging
- **Problem:** Uses `print()` in scripts, no structured logging configured
- **Blocks:** Log aggregation, monitoring
- **Priority:** Medium

### Health Check Depth
- **Problem:** `/health` only returns static JSON; doesn't check dependencies
- **Blocks:** Proper load balancer health checks
- **Priority:** Medium

### API Pagination
- **Problem:** List endpoints lack pagination limits
- **Files:** `/Users/mac/FAagents/fa-agents/backend/api/tasks.py`, `/Users/mac/FAagents/fa-agents/backend/api/reports.py`
- **Blocks:** Large dataset handling
- **Priority:** Low

## Test Coverage Gaps

**Untested areas:**
- All agent logic (`agents/fundamental.py`, `agents/sentiment.py`, `agents/strategist.py`)
- Data source clients (`data/akshare_client.py`, `data/tushare_client.py`)
- Graph workflow execution (`graph/builder.py`, `graph/nodes.py`)
- Report generation (`report/generator.py`)
- Token tracking (`utils/token_tracker.py`)

**Risk:** Changes to LLM prompts or parsing logic could break without detection

**Priority:** High - add unit tests for parsing logic, integration tests for graph

## Hardcoded Values

### Timeouts
- `agents/base.py:53` - 200 second subprocess timeout
- `agents/base.py:47` - 180 second curl timeout
- `scripts/daily_task.py:27` - 300 second HTTP timeout
- `core/config.py:29` - 300 second task timeout

### Token Limits
- `agents/base.py:30` - 3000 max tokens for user prompt truncation
- `agents/base.py:40` - temperature 0.3 hardcoded
- `agents/strategist.py:67` - 2000 max tokens for view generation
- `utils/text_processor.py:42` - 2000 default max tokens for truncation

### Data Limits
- `agents/sentiment.py:33` - Only first 5 news items processed
- `agents/router.py:52` - Only last 5 price records kept
- `data/tushare_client.py` - 7 day cache for stock basic, 24h for financial, 1h for price

### Stock Mapping
- `agents/router.py:8-20` - Hardcoded 10-stock name mapping table

## Error Handling Gaps

### Bare Exception Handling
- **Issue:** Multiple `except Exception:` blocks swallow errors silently
- **Files:**
  - `/Users/mac/FAagents/fa-agents/backend/data/akshare_client.py` (lines 17, 31, 50, 76, 125, 144)
  - `/Users/mac/FAagents/fa-agents/backend/data/tushare_client.py` (lines 19, 31)
  - `/Users/mac/FAagents/fa-agents/backend/models/crud.py` (line 14)
  - `/Users/mac/FAagents/fa-agents/backend/agents/router.py` (line 45)
- **Impact:** Errors logged nowhere, difficult debugging
- **Fix:** Log exceptions before returning None; use specific exception types

### No LLM Error Recovery
- **Issue:** LLM failures return error strings instead of raising exceptions
- **Files:** `/Users/mac/FAagents/fa-agents/backend/agents/base.py` (lines 57, 60, 73)
- **Impact:** Downstream agents receive error text as data
- **Fix:** Raise `AgentException` for LLM failures; add retry logic

### Database Errors Not Propagated
- **Issue:** CRUD operations catch and suppress exceptions
- **Files:** `/Users/mac/FAagents/fa-agents/backend/models/crud.py`
- **Impact:** API returns success while database operation failed
- **Fix:** Let exceptions propagate to FastAPI exception handlers

## Documentation Gaps

- No API documentation beyond README
- No architecture decision records (ADRs)
- No deployment documentation
- No troubleshooting guide
- No environment setup guide for different platforms

## Dependencies at Risk

### Akshare Stability
- **Risk:** Akshare is community-maintained, API changes frequently
- **Impact:** Data source could break on upgrade
- **Migration plan:** Maintain abstraction layer; add version pinning

### Tiktoken for Chinese
- **Risk:** Uses `cl100k_base` encoder; Chinese token estimation fallback is approximate
- **Impact:** Token budget may be inaccurate for Chinese text
- **Migration plan:** Use model-specific encoder when available

---

*Concerns audit: 2026-04-23*
