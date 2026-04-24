---
phase: 01-foundation-hardening
plan: 02
subsystem: agent-output-validation

tags: [tenacity, retry, pydantic, structured-output, fastapi, exception-handlers, env-config]

# Dependency graph
requires:
  - 01-foundation-hardening-01
provides:
  - Tenacity retry decorators with exponential backoff for LLM calls
  - Pydantic v2 schemas for Fundamental, Sentiment, Strategist agent outputs
  - Structured output with text fallback for all 3 analysis agents
  - FastAPI exception handlers with sanitized JSON responses
  - Documented .env.example with all FA_* variables
affects:
  - 01-foundation-hardening-03
  - 02-data-layer

tech-stack:
  added:
    - tenacity>=8.0.0
  patterns:
    - Retry decorator pattern with tenacity
    - Pydantic structured output with extra="forbid"
    - Graceful degradation: structured → text fallback
    - FastAPI exception_handler for custom exception hierarchy

key-files:
  created:
    - fa-agents/backend/llm/retry.py
    - fa-agents/backend/agents/schemas.py
    - fa-agents/backend/.env.example
  modified:
    - fa-agents/backend/requirements.txt
    - fa-agents/backend/agents/base.py
    - fa-agents/backend/agents/fundamental.py
    - fa-agents/backend/agents/sentiment.py
    - fa-agents/backend/agents/strategist.py
    - fa-agents/backend/main.py
    - fa-agents/backend/llm/__init__.py

key-decisions:
  - "Retry only on transient failures: ConnectionError, TimeoutError, LLMProviderException"
  - "ValidationException is NOT retried — schema mismatch is a logic error"
  - "All agents have try/except fallback to text mode for backward compatibility"
  - "Exception handlers sanitize messages: LLM errors return generic 'temporarily unavailable'"
  - "TokenBudgetExceeded returns 429 (rate limit semantic), TaskTimeout returns 504"

requirements-completed:
  - AGENT-04
  - AGENT-05
  - DEV-03

# Metrics
duration: 14min
completed: 2026-04-24
---

# Phase 1 Plan 2: Structured Output Validation, Retry & Error Handling Summary

**Implemented tenacity-based retry with exponential backoff for LLM calls, Pydantic structured output schemas for all agents, FastAPI exception handlers with sanitized responses, and a fully documented .env.example template.**

## Performance

- **Duration:** 14 min
- **Started:** 2026-04-24T02:27:51Z
- **Completed:** 2026-04-24T02:42:17Z
- **Tasks:** 4
- **Files modified:** 9

## Accomplishments

- **Retry module** (`llm/retry.py`): `llm_retry` decorator using tenacity with `stop_after_attempt(3)`, `wait_exponential_jitter(initial=1s, max=60s, jitter=2s)`, retrying only on `ConnectionError`, `TimeoutError`, `LLMProviderException`
- **Pydantic schemas** (`agents/schemas.py`): 6 models — `RiskFactor`, `FundamentalAnalysisOutput`, `NewsItem`, `SentimentAnalysisOutput`, `ViewpointOutput`, `StrategistOutput` — all with `extra="forbid"`, `Literal` enums, and field constraints
- **Agent refactoring**: All 3 agents (Fundamental, Sentiment, Strategist) now use `_call_structured()` with their respective schemas, catching exceptions and falling back to text mode for backward compatibility
- **FastAPI exception handlers**: 7 handlers covering the full exception hierarchy with appropriate HTTP status codes (500, 502, 503, 422, 429, 504) and sanitized JSON responses
- **Environment documentation**: `.env.example` with all `FA_*` variables, section comments, and requirement references (AGENT-03, DEV-03, AGENT-05)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create retry module with tenacity decorators** - `aecbb72` (feat)
2. **Task 2: Create Pydantic schemas for agent structured outputs** - `bb37c1c` (feat)
3. **Task 3: Refactor agents to use structured output** - `d93de8c` (feat)
4. **Task 4: Add FastAPI exception handlers and .env.example** - `f21d154` (feat)

## Files Created/Modified

- `fa-agents/backend/requirements.txt` - Added `tenacity>=8.0.0`
- `fa-agents/backend/llm/retry.py` - `llm_retry` decorator, `LLMRetryConfig`, `LLM_RETRY_PREDICATE`
- `fa-agents/backend/llm/__init__.py` - Exports `llm_retry`, `LLMRetryConfig`
- `fa-agents/backend/agents/base.py` - Added `@llm_retry` to `_call_llm` and `_call_structured`
- `fa-agents/backend/agents/schemas.py` - 6 Pydantic v2 models with `extra="forbid"` and field validation
- `fa-agents/backend/agents/fundamental.py` - Uses `FundamentalAnalysisOutput` with text fallback
- `fa-agents/backend/agents/sentiment.py` - Uses `SentimentAnalysisOutput` with text fallback
- `fa-agents/backend/agents/strategist.py` - Uses `StrategistOutput` with two-stage text fallback
- `fa-agents/backend/main.py` - 7 exception handlers + `configure_logging` on startup
- `fa-agents/backend/.env.example` - Comprehensive documented environment variable template

## Decisions Made

- Retry only on transient failures (`ConnectionError`, `TimeoutError`, `LLMProviderException`); `ValidationException` is NOT retried because schema mismatch is a logic error, not a transient failure
- All agents implement try/except around `_call_structured()` with fallback to text mode — preserves backward compatibility with existing report generators that expect text
- Exception handlers sanitize error messages: `LLMProviderException` returns generic "LLM service temporarily unavailable" instead of raw provider error to prevent information disclosure
- `TokenBudgetExceeded` returns HTTP 429 (rate limit semantic) rather than 500
- `TaskTimeout` returns HTTP 504 (gateway timeout semantic)

## Deviations from Plan

None - plan executed exactly as written.

## Threat Model Compliance

| Threat ID | Status | Verification |
|-----------|--------|--------------|
| T-02-01 Information Disclosure | Mitigated | Exception handlers sanitize messages; no stack traces in production responses |
| T-02-02 Denial of Service | Mitigated | `stop_after_attempt(3)` limits retries; exponential backoff prevents thundering herd |
| T-02-03 Tampering | Mitigated | All schemas use `extra="forbid"`; `Literal` types enforce enum values |
| T-02-04 Repudiation | Accepted | Logging captures errors with request path; sufficient for v1 debugging |

## Issues Encountered

- No Python interpreter available as `python` command; used `python3` for verification
- LangChain dependencies not installed in system Python; verification performed via file content analysis instead of runtime imports
- No deviations or blockers encountered

## User Setup Required

None. Existing `.env` files continue to work. New optional env vars for retry configuration:
- `FA_LLM_MAX_RETRIES` (default: 3)
- `FA_LLM_RETRY_BASE_DELAY` (default: 1.0)

## Next Phase Readiness

- Structured output foundation complete — ready for report template integration (Plan 01-03, AGENT-04)
- Retry mechanism in place — all LLM calls resilient to transient failures
- Exception handling complete — API consumers receive clear, sanitized error responses
- Environment configuration documented — new developers can onboard with `.env.example`

## Self-Check: PASSED

- [x] All created files exist on disk
- [x] All commits exist in git history (aecbb72, bb37c1c, d93de8c, f21d154)
- [x] tenacity in requirements.txt
- [x] All schemas use extra="forbid"
- [x] All agents import from agents.schemas
- [x] All agents have try/except fallback to text mode
- [x] Exception handlers return consistent JSON structure
- [x] .env.example documents all FA_* variables from config.py
- [x] No modifications to STATE.md or ROADMAP.md (orchestrator-owned)

---
*Phase: 01-foundation-hardening*
*Completed: 2026-04-24*
