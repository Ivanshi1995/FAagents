---
phase: 01-foundation-hardening
plan: 01
subsystem: llm-infrastructure
tags: [langchain, pydantic-settings, loguru, secretstr, chatmodel, ollama, openai, deepseek, anthropic]

# Dependency graph
requires: []
provides:
  - LLM provider factory supporting 4 providers (ollama/openai/deepseek/anthropic)
  - pydantic-settings v2 configuration with env_prefix FA_, SecretStr, field validation
  - Structured logging with JSON/text formats and secret redaction
  - Refactored BaseAgent using LangChain ChatModel with _call_structured support
  - Expanded exception hierarchy with LLMProviderException, ValidationException, ConfigException
affects:
  - 01-foundation-hardening-02
  - 01-foundation-hardening-03
  - 02-data-layer

# Tech tracking
tech-stack:
  added:
    - langchain-openai>=0.3.0
    - langchain-anthropic>=0.3.0
    - loguru>=0.7.0
  patterns:
    - Factory pattern for LLM provider creation
    - pydantic-settings v2 with SettingsConfigDict
    - SecretStr for all API keys and tokens
    - LangChain ChatModel interface with SystemMessage/HumanMessage
    - Structured output via with_structured_output

key-files:
  created:
    - fa-agents/backend/llm/__init__.py
    - fa-agents/backend/llm/providers.py
    - fa-agents/backend/llm/factory.py
    - fa-agents/backend/core/logging.py
  modified:
    - fa-agents/backend/requirements.txt
    - fa-agents/backend/core/config.py
    - fa-agents/backend/core/exceptions.py
    - fa-agents/backend/agents/base.py

key-decisions:
  - "Used Optional[] instead of | union syntax for Python 3.9 compatibility"
  - "max_retries=0 on cloud providers — tenacity handles retries in future plan (AGENT-05)"
  - "loguru chosen over structlog for simplicity at current scale"
  - "DeepSeek uses ChatOpenAI with custom base_url (OpenAI-compatible API)"
  - "_call_structured uses json_mode for ollama, function_calling for cloud providers"

patterns-established:
  - "All API keys use SecretStr with get_secret_value() at use point"
  - "Logger obtained via get_logger(name) with module binding"
  - "LLM calls raise exceptions instead of returning error strings"
  - "Factory resolves provider from settings.llm_provider when not specified"

requirements-completed:
  - AGENT-03
  - DEV-04

# Metrics
duration: 14min
completed: 2026-04-24
---

# Phase 1 Plan 1: LLM Provider Abstraction & Configuration Summary

**Replaced hardcoded Ollama subprocess curl with LangChain ChatModel factory supporting 4 providers, upgraded config to pydantic-settings v2 with SecretStr, and added structured logging with secret redaction.**

## Performance

- **Duration:** 14 min
- **Started:** 2026-04-24T10:08:00Z
- **Completed:** 2026-04-24T10:22:00Z
- **Tasks:** 3
- **Files modified:** 8

## Accomplishments

- LLM provider factory (`create_llm`) supporting Ollama, OpenAI, DeepSeek, and Anthropic
- pydantic-settings v2 configuration with `FA_` env prefix, field validators, and SecretStr for all credentials
- Structured logging module with JSON/text output formats and automatic API key redaction
- Refactored BaseAgent using LangChain `SystemMessage`/`HumanMessage` + `llm.invoke()`
- New `_call_structured` method for Pydantic-validated structured LLM outputs
- Full backward compatibility — all 4 existing agents (Router, Fundamental, Sentiment, Strategist) instantiate without changes

## Task Commits

Each task was committed atomically:

1. **Task 1: Upgrade dependencies and create LLM provider layer** - `67aff92` (feat)
2. **Task 2: Upgrade configuration management and add structured logging** - `9446017` (feat)
3. **Task 3: Refactor BaseAgent to use LangChain ChatModel interface** - `d6bd088` (feat)

## Files Created/Modified

- `fa-agents/backend/requirements.txt` - Added langchain-openai, langchain-anthropic, loguru; upgraded langchain/langchain-ollama/langchain-core to >=0.3.0
- `fa-agents/backend/llm/__init__.py` - Package exports: create_llm, PROVIDER_MAP, ProviderConfig
- `fa-agents/backend/llm/providers.py` - ProviderConfig dataclass and PROVIDER_MAP for 4 providers
- `fa-agents/backend/llm/factory.py` - create_llm() factory with provider validation and API key checks
- `fa-agents/backend/core/config.py` - pydantic-settings v2 with SettingsConfigDict, env_prefix="FA_", SecretStr, field validators
- `fa-agents/backend/core/logging.py` - get_logger(), configure_logging() with JSON/text formats and secret redaction
- `fa-agents/backend/core/exceptions.py` - Added LLMProviderException, ValidationException, ConfigException, to_dict()
- `fa-agents/backend/agents/base.py` - Refactored to use LangChain ChatModel, added _call_structured, token tracking with fallback

## Decisions Made

- Used `Optional[]` instead of `|` union syntax because the environment runs Python 3.9 (union syntax requires 3.10+)
- Set `max_retries=0` on cloud ChatOpenAI/ChatAnthropic instances because tenacity-based retry will be added in Plan 01-02 (AGENT-05)
- Chose `loguru` over `structlog` for simplicity at current scale; JSON format still supported
- DeepSeek uses `ChatOpenAI` with `base_url="https://api.deepseek.com"` per OpenAI-compatible API pattern
- `_call_structured` uses `json_mode` for Ollama and `function_calling` for cloud providers based on capability flags

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Python 3.9 incompatible union syntax (`str | None`)**
- **Found during:** Task 1 (LLM layer creation)
- **Issue:** `str | None` and `dict[str, ...]` syntax used in factory.py and providers.py caused `TypeError` on Python 3.9
- **Fix:** Replaced all `|` union syntax with `Optional[]` and `Dict[]` from `typing` module; added `from __future__ import annotations` where helpful
- **Files modified:** `fa-agents/backend/llm/factory.py`, `fa-agents/backend/llm/providers.py`
- **Verification:** Import test passes after fix
- **Committed in:** `67aff92` (Task 1 commit)

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** Minimal — syntax compatibility fix only, no behavioral change.

## Issues Encountered

- Python 3.9 environment required `Optional[]` instead of `|` union syntax. Fixed inline during Task 1.
- No other issues encountered.

## User Setup Required

None - no external service configuration required. Existing `.env` file continues to work. New optional env vars:
- `FA_OPENAI_API_KEY`, `FA_DEEPSEEK_API_KEY`, `FA_ANTHROPIC_API_KEY` — only needed when switching to cloud providers
- `FA_LOG_LEVEL`, `FA_LOG_FORMAT` — optional logging configuration

## Next Phase Readiness

- LLM abstraction complete — ready for retry mechanism (Plan 01-02, AGENT-05)
- Structured output foundation in place — ready for agent output schemas (Plan 01-03, AGENT-04)
- Configuration and logging infrastructure stable — all downstream plans can build on this foundation

## Self-Check: PASSED

- [x] All created files exist on disk
- [x] All commits exist in git history (67aff92, 9446017, d6bd088)
- [x] No subprocess/curl in project source files
- [x] SecretStr used for all API keys in config
- [x] llm/ directory has __init__.py, factory.py, providers.py
- [x] All 4 existing agents instantiate successfully

---
*Phase: 01-foundation-hardening*
*Completed: 2026-04-24*
