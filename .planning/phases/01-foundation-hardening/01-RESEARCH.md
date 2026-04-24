# Phase 1: Foundation Hardening - Research

**Researched:** 2026-04-23
**Domain:** Python Agent Infrastructure - LLM Abstraction, Validation, Retry, Config Management
**Confidence:** HIGH

## Summary

This research covers the implementation of production-ready agent infrastructure for the FA Agents project. The current codebase has a hardcoded Ollama integration via subprocess calls that needs to be replaced with a proper abstraction layer supporting multiple LLM providers (Ollama, OpenAI, DeepSeek, Anthropic), structured output validation, retry mechanisms, and improved configuration management.

**Key findings:**

1. **LLM Provider Abstraction:** LangChain's `init_chat_model()` provides the cleanest abstraction for runtime-configurable LLM providers. Combined with `langchain-ollama`, `langchain-openai`, and `langchain-anthropic` packages, this enables seamless switching between local and cloud providers via configuration.

2. **Structured Output Validation:** Pydantic v2's `model_validate_json()` with `with_structured_output()` from LangChain provides the standard pattern for enforcing schemas on LLM responses. This replaces the current raw text parsing with type-safe validation.

3. **Retry Mechanism:** The `tenacity` library (v9.1.2) is the de facto standard for Python retry logic, offering exponential backoff, jitter, and customizable retry conditions via decorators.

4. **Configuration Management:** `pydantic-settings` (v2.11.0) extends Pydantic's validation to environment variables and `.env` files, supporting nested configs, secrets management, and type coercion.

**Primary recommendation:** Adopt LangChain's model abstraction with Pydantic validation, tenacity for retries, and pydantic-settings for configuration. This stack is well-documented, actively maintained, and integrates cleanly with the existing FastAPI/LangGraph architecture.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| LLM Provider Abstraction | Agent Layer (backend/agents/) | Config Layer | Agents own the LLM interface; config provides credentials/settings |
| Structured Output Validation | Agent Layer | Pydantic Models | Validation happens at agent output boundaries |
| Retry Mechanism | Agent Layer (decorators) | Core Exceptions | Retry logic wraps LLM calls in BaseAgent |
| Error Handling | Core Layer (backend/core/) | API Layer | Centralized exception hierarchy with FastAPI handlers |
| Configuration Management | Core Layer (backend/core/config.py) | Environment | Single source of truth for all settings |
| Logging | Core Layer | All Layers | Structured logging configured centrally, used everywhere |

## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| AGENT-03 | LLM provider abstraction (Ollama + cloud API switchable) | LangChain `init_chat_model()` with configurable providers [VERIFIED: Context7 langchain docs] |
| AGENT-04 | Structured output validation for agent responses | Pydantic `BaseModel` + `with_structured_output()` + `model_validate_json()` [VERIFIED: Context7 pydantic docs] |
| AGENT-05 | Agent retry mechanism on LLM failure | `tenacity` library with exponential backoff and jitter [VERIFIED: pip registry v9.1.2] |
| DEV-03 | Error handling and logging improvements | FastAPI exception handlers + structlog/loguru for structured logging [CITED: FastAPI docs patterns] |
| DEV-04 | Configuration management (environment-based) | `pydantic-settings` with `SettingsConfigDict` [VERIFIED: Context7 pydantic-settings docs] |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| langchain | 0.3.28 | LLM abstraction framework | De facto standard for Python LLM apps, provider-agnostic interface [VERIFIED: pip registry] |
| langchain-core | 1.1.41 | Base abstractions and messages | Core interfaces for chat models, messages, output parsers [VERIFIED: pip registry] |
| langchain-ollama | 0.3.10 | Ollama local model integration | Official LangChain partner package for local LLMs [VERIFIED: pip registry] |
| langchain-openai | 0.3.35 | OpenAI/DeepSeek API integration | Official partner package, DeepSeek uses OpenAI-compatible API [VERIFIED: pip registry] |
| langchain-anthropic | 0.3.22 | Claude API integration | Official partner package for Anthropic models [VERIFIED: pip registry] |
| pydantic | 2.12.5 | Data validation and serialization | Fast, Rust-core validation with excellent JSON support [VERIFIED: pip registry] |
| pydantic-settings | 2.11.0 | Environment-based configuration | Extends Pydantic for 12-factor app config management [VERIFIED: pip registry] |
| tenacity | 9.1.2 | Retry logic with backoff | Apache 2.0, battle-tested, used by major projects [VERIFIED: pip registry] |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| structlog | 25.2.0 | Structured logging | When JSON logs needed for log aggregation [ASSUMED: standard practice] |
| loguru | 0.7.3 | Modern logging interface | Simpler than stdlib logging, good for development [ASSUMED: developer preference] |
| python-json-logger | 3.3.0 | JSON log formatting | For production log parsing [ASSUMED: production deployments] |

### Installation
```bash
pip install langchain==0.3.28 langchain-core==1.1.41 \
    langchain-ollama==0.3.10 langchain-openai==0.3.35 \
    langchain-anthropic==0.3.22 pydantic==2.12.5 \
    pydantic-settings==2.11.0 tenacity==9.1.2
```

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| LangChain | LiteLLM | LiteLLM is simpler but LangChain integrates better with LangGraph |
| tenacity | backoff | backoff is lighter but tenacity has more features and community |
| pydantic-settings | python-dotenv + os.environ | pydantic-settings provides validation and type safety |
| structlog | stdlib logging | stdlib works but structlog offers better structured output |

## Architecture Patterns

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           FastAPI Application                            │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────┐  │
│  │  /research/*    │  │  /tasks/*       │  │  /reports/*             │  │
│  │  Endpoints      │  │  Endpoints      │  │  Endpoints              │  │
│  └────────┬────────┘  └────────┬────────┘  └───────────┬─────────────┘  │
│           └────────────────────┼───────────────────────┘                │
│                                ▼                                        │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    Exception Handlers (DEV-03)                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │   │
│  │  │ FAAgentsExc  │  │ Validation   │  │ LLM/Agent Errors     │  │   │
│  │  │ Handler      │  │ Error Handler│  │ Handler              │  │   │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                ▼                                        │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                      LangGraph Orchestration                     │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐        │   │
│  │  │ Router   │──▶│Fundamental│──▶│ Sentiment│──▶│Strategist│        │   │
│  │  │ Agent    │  │ Agent    │  │ Agent    │  │ Agent    │        │   │
│  │  └──────────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘        │   │
│  │                     │             │             │              │   │
│  │                     └─────────────┴─────────────┘              │   │
│  │                                   ▼                            │   │
│  │                     ┌─────────────────────┐                    │   │
│  │                     │ LLM Provider (AGENT-03)                  │   │
│  │                     │ ┌─────────────────┐ │                    │   │
│  │                     │ │ init_chat_model │ │                    │   │
│  │                     │ │ configurable    │ │                    │   │
│  │                     │ └────────┬────────┘ │                    │   │
│  │                     └──────────┼──────────┘                    │   │
│  └────────────────────────────────┼────────────────────────────────┘   │
│                                   ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    LLM Provider Implementations                  │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │   │
│  │  │ ChatOllama   │  │ ChatOpenAI   │  │ ChatAnthropic        │  │   │
│  │  │ (local)      │  │ (OpenAI/     │  │ (Claude)             │  │   │
│  │  │              │  │ DeepSeek)    │  │                      │  │   │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                   ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │                    Supporting Infrastructure                     │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │   │
│  │  │ Retry Decor  │  │ Structured   │  │ Token Tracker        │  │   │
│  │  │ (tenacity)   │  │ Output (AGENT-04)                      │  │   │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘  │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │   │
│  │  │ Settings     │  │ Logging      │  │ Validation           │  │   │
│  │  │ (DEV-04)     │  │ (DEV-03)     │  │ (Pydantic)           │  │   │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

### Recommended Project Structure

```
backend/
├── core/
│   ├── __init__.py
│   ├── config.py              # pydantic-settings configuration (DEV-04)
│   ├── exceptions.py          # Exception hierarchy (DEV-03)
│   ├── logging.py             # Structured logging setup (DEV-03)
│   └── dependencies.py        # FastAPI dependencies
├── agents/
│   ├── __init__.py
│   ├── base.py                # BaseAgent with LLM abstraction (AGENT-03)
│   ├── router.py              # RouterAgent
│   ├── fundamental.py         # FundamentalAgent with structured output (AGENT-04)
│   ├── sentiment.py           # SentimentAgent
│   ├── strategist.py          # StrategistAgent
│   └── schemas.py             # Pydantic schemas for agent outputs (AGENT-04)
├── llm/                       # NEW: LLM provider layer (AGENT-03)
│   ├── __init__.py
│   ├── factory.py             # LLM factory with init_chat_model
│   ├── providers.py           # Provider-specific configurations
│   └── retry.py               # Retry decorators (AGENT-05)
├── graph/
│   ├── __init__.py
│   ├── builder.py
│   ├── nodes.py
│   └── state.py
└── main.py                    # FastAPI app with exception handlers
```

### Pattern 1: LLM Provider Abstraction with init_chat_model

**What:** Create a configurable LLM instance that can switch providers at runtime based on settings.

**When to use:** When you need to support multiple LLM providers with a unified interface.

**Example:**
```python
# Source: Context7 LangChain docs (/websites/langchain_oss_python_langchain)
from langchain.chat_models import init_chat_model
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from core.config import settings

def create_llm(provider: str | None = None, **kwargs):
    """Create configurable LLM instance.
    
    Provider can be: "ollama", "openai", "anthropic", "deepseek"
    """
    provider = provider or settings.llm_provider
    
    if provider == "ollama":
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_url,
            temperature=kwargs.get("temperature", 0.3),
        )
    elif provider in ("openai", "deepseek"):
        # DeepSeek uses OpenAI-compatible API
        base_url = "https://api.deepseek.com" if provider == "deepseek" else None
        return ChatOpenAI(
            model=settings.openai_model if provider == "openai" else settings.deepseek_model,
            api_key=settings.openai_api_key if provider == "openai" else settings.deepseek_api_key,
            base_url=base_url,
            temperature=kwargs.get("temperature", 0.3),
        )
    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=settings.anthropic_model,
            api_key=settings.anthropic_api_key,
            temperature=kwargs.get("temperature", 0.3),
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")

# Runtime configuration via LangChain's configurable fields
configurable_llm = init_chat_model(temperature=0.3)

# Use with different providers at runtime
result = configurable_llm.invoke(
    "Analyze this stock",
    config={"configurable": {"model": "gpt-4", "model_provider": "openai"}}
)
```

### Pattern 2: Structured Output with Pydantic Validation

**What:** Define output schemas as Pydantic models and validate LLM responses against them.

**When to use:** When agent outputs need to be machine-readable and type-safe.

**Example:**
```python
# Source: Context7 LangChain docs + Pydantic docs
from pydantic import BaseModel, Field
from typing import Literal

class FundamentalAnalysis(BaseModel):
    """Structured output for fundamental analysis."""
    revenue_growth: str = Field(description="营收增长分析")
    profit_quality: str = Field(description="盈利质量评估")
    valuation_assessment: str = Field(description="估值合理性判断")
    risk_factors: list[str] = Field(description="核心风险点列表")
    overall_rating: Literal["bullish", "neutral", "bearish"] = Field(
        description="整体评级"
    )
    confidence_score: float = Field(
        ge=0, le=1,
        description="置信度评分 0-1"
    )

class FundamentalAgent(BaseAgent):
    def run(self, state: dict) -> dict:
        # ... prepare prompts ...
        
        # Create structured LLM
        structured_llm = self.llm.with_structured_output(
            FundamentalAnalysis,
            method="json_mode",  # or "function_calling" for supported models
        )
        
        # Invoke with automatic validation
        try:
            result = structured_llm.invoke([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ])
            # result is already a FundamentalAnalysis instance
            return {
                "fundamental_analysis": result.model_dump(),
                "status": "running"
            }
        except Exception as e:
            # Handle validation errors
            return self._handle_structured_output_error(e)
```

### Pattern 3: Retry with Tenacity

**What:** Use tenacity decorators to add exponential backoff retry to LLM calls.

**When to use:** When LLM calls may fail due to rate limits, network issues, or transient errors.

**Example:**
```python
# Source: tenacity docs patterns + Context7 LangChain retry middleware patterns
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential_jitter,
    retry_if_exception_type,
    before_sleep_log
)
import logging

logger = logging.getLogger(__name__)

class LLMRetryConfig:
    """Standard retry configuration for LLM calls."""
    
    DEFAULT = {
        "stop": stop_after_attempt(3),
        "wait": wait_exponential_jitter(initial=1, max=60, jitter=2),
        "retry": retry_if_exception_type((
            ConnectionError,
            TimeoutError,
            RateLimitError,  # Custom exception
        )),
        "before_sleep": before_sleep_log(logger, logging.WARNING),
        "reraise": True,
    }
    
    AGGRESSIVE = {
        "stop": stop_after_attempt(5),
        "wait": wait_exponential_jitter(initial=1, max=120, jitter=2),
        "retry": retry_if_exception_type((Exception,)),
        "before_sleep": before_sleep_log(logger, logging.WARNING),
    }

# Apply to LLM call method
class BaseAgent:
    @retry(**LLMRetryConfig.DEFAULT)
    def _call_llm_with_retry(self, messages: list, **kwargs) -> str:
        """Call LLM with automatic retry on failure."""
        return self.llm.invoke(messages, **kwargs)

# Or use as context manager for more control
from tenacity import Retrying

def call_llm_safe(self, messages):
    for attempt in Retrying(
        stop=stop_after_attempt(3),
        wait=wait_exponential_jitter(initial=1, max=60),
        retry=retry_if_exception_type((ConnectionError, TimeoutError)),
    ):
        with attempt:
            return self.llm.invoke(messages)
```

### Pattern 4: Pydantic Settings for Configuration

**What:** Use pydantic-settings to load configuration from environment variables and .env files with validation.

**When to use:** For all application configuration, especially secrets and environment-specific settings.

**Example:**
```python
# Source: Context7 pydantic-settings docs
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Ignore extra env vars not defined here
    )
    
    # Database
    database_url: str = "postgresql://fauser:fapass@localhost:5432/fa_agents"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # LLM Provider Configuration
    llm_provider: str = Field(default="ollama", pattern="^(ollama|openai|anthropic|deepseek)$")
    
    # Ollama settings
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:14b"
    
    # OpenAI settings
    openai_api_key: SecretStr = Field(default="")
    openai_model: str = "gpt-4"
    
    # DeepSeek settings (OpenAI-compatible)
    deepseek_api_key: SecretStr = Field(default="")
    deepseek_model: str = "deepseek-chat"
    
    # Anthropic settings
    anthropic_api_key: SecretStr = Field(default="")
    anthropic_model: str = "claude-3-sonnet-20240229"
    
    # Logging
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")
    log_format: str = Field(default="json", pattern="^(json|text)$")
    
    # Token control
    max_tokens_per_task: int = Field(default=8000, ge=1000)
    
    # Timeouts
    task_timeout: int = Field(default=300, ge=30)
    llm_timeout: int = Field(default=60, ge=10)
    
    # Retry configuration
    llm_max_retries: int = Field(default=3, ge=1, le=10)
    llm_retry_base_delay: float = Field(default=1.0, ge=0.1)

settings = Settings()
```

### Pattern 5: FastAPI Exception Handlers

**What:** Register custom exception handlers in FastAPI to convert exceptions to proper HTTP responses.

**When to use:** For all custom exceptions that need specific HTTP status codes and response formats.

**Example:**
```python
# Source: FastAPI documentation patterns
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from core.exceptions import FAAgentsException, AgentException, DataSourceException

app = FastAPI()

@app.exception_handler(FAAgentsException)
async def fa_agents_exception_handler(request: Request, exc: FAAgentsException):
    """Handle all FA Agents exceptions."""
    return JSONResponse(
        status_code=500,
        content={
            "error": exc.__class__.__name__,
            "message": str(exc),
            "code": "INTERNAL_ERROR"
        }
    )

@app.exception_handler(AgentException)
async def agent_exception_handler(request: Request, exc: AgentException):
    """Handle agent execution errors."""
    return JSONResponse(
        status_code=502,  # Bad Gateway - upstream LLM issue
        content={
            "error": "AgentError",
            "message": str(exc),
            "code": "AGENT_EXECUTION_FAILED"
        }
    )

@app.exception_handler(DataSourceException)
async def data_source_exception_handler(request: Request, exc: DataSourceException):
    """Handle data source errors."""
    return JSONResponse(
        status_code=503,  # Service Unavailable
        content={
            "error": "DataSourceError",
            "message": str(exc),
            "code": "DATA_FETCH_FAILED"
        }
    )
```

### Anti-Patterns to Avoid

- **Hardcoded LLM calls:** Current BaseAgent uses subprocess curl - this breaks portability and error handling. Use LangChain's ChatModel interface instead.
- **Raw text parsing:** Current agents parse raw LLM text output. Use `with_structured_output()` for type-safe responses.
- **Silent failures:** Current code returns error strings like `[LLM调用失败]`. Raise proper exceptions and let FastAPI handlers convert to HTTP responses.
- **Global state mutation:** Avoid modifying global settings objects. Pass configuration explicitly or use dependency injection.
- **Infinite retries:** Never retry without limits. Always use `stop_after_attempt` with tenacity.
- **Secrets in code:** Never hardcode API keys. Use `SecretStr` from Pydantic to prevent accidental logging of credentials.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| LLM provider switching | Custom abstraction layer | LangChain `init_chat_model()` + provider packages | LangChain handles provider quirks, retries, streaming, and error normalization across 100+ providers [VERIFIED: Context7 docs] |
| JSON output validation | Regex parsing or manual JSON | Pydantic `model_validate_json()` + `with_structured_output()` | Pydantic provides fast Rust-based validation, clear error messages, and type safety [VERIFIED: Context7 pydantic docs] |
| Retry logic | Custom retry loops | `tenacity` library | Battle-tested by major projects, handles jitter, exponential backoff, and circuit breaking [VERIFIED: pip registry] |
| Configuration loading | os.environ.get() everywhere | `pydantic-settings` | Type-safe, validates on startup, supports .env files, secrets masking [VERIFIED: Context7 pydantic-settings docs] |
| Structured logging | print() or basic logging | `structlog` or `loguru` | JSON output, context binding, and log aggregation ready [ASSUMED: production best practice] |
| HTTP client for LLM APIs | urllib or raw requests | LangChain's built-in HTTP handling | Handles authentication, timeouts, streaming, and retries consistently |

**Key insight:** The current implementation hand-rolls LLM calls via subprocess curl, which is brittle and untestable. LangChain's abstraction has solved these problems across hundreds of providers - use it.

## Common Pitfalls

### Pitfall 1: LLM Provider API Incompatibility
**What goes wrong:** Different providers have incompatible message formats, parameter names, and response structures. Code written for OpenAI breaks with Ollama.

**Why it happens:** Each provider evolved independently. Ollama uses `/api/generate`, OpenAI uses `/v1/chat/completions`, Anthropic has its own format.

**How to avoid:** Use LangChain's unified `BaseChatModel` interface. All provider-specific packages (`langchain-openai`, `langchain-ollama`, etc.) implement this interface.

**Warning signs:** Conditional logic like `if provider == "openai": ... elif provider == "ollama": ...` scattered through code.

### Pitfall 2: Structured Output Validation Failures
**What goes wrong:** LLM returns malformed JSON or missing required fields, causing Pydantic validation errors that crash the agent.

**Why it happens:** LLMs are probabilistic and may hallucinate or truncate output. JSON mode helps but doesn't guarantee validity.

**How to avoid:** 
1. Use `with_structured_output()` which handles retries internally
2. Wrap validation in try/except with fallback to raw text
3. Add retry decorator for validation failures
4. Use `method="json_mode"` for Ollama (supports it natively)

**Warning signs:** `ValidationError` exceptions bubbling up to API layer without handling.

### Pitfall 3: Retry Storm on Permanent Errors
**What goes wrong:** Retrying on 4xx errors or invalid API keys wastes resources and delays failure detection.

**Why it happens:** Default retry configs retry on all exceptions, including client errors that will never succeed.

**How to avoid:** 
1. Only retry on transient errors (ConnectionError, TimeoutError, 5xx status codes)
2. Don't retry on authentication errors (401, 403)
3. Don't retry on validation errors (400, 422)
4. Use `retry_if_exception_type` with specific exceptions

**Warning signs:** Logs showing repeated identical errors over minutes.

### Pitfall 4: Secrets Leakage in Logs
**What goes wrong:** API keys appear in error messages, stack traces, or log files.

**Why it happens:** Default string representation of objects includes all fields. Exceptions may include request details with headers.

**How to avoid:**
1. Use Pydantic's `SecretStr` for all credentials
2. Configure logging to redact sensitive patterns
3. Never include full request objects in exception messages
4. Use `repr=False` on sensitive fields

**Warning signs:** Seeing API key fragments in log files or error responses.

### Pitfall 5: Configuration Loading Order Issues
**What goes wrong:** Settings loaded before .env file is found, or environment variables not overriding file values.

**Why it happens:** Pydantic-settings has specific precedence rules: kwargs > env vars > env file > defaults. Misunderstanding this causes confusion.

**How to avoid:**
1. Document the precedence clearly
2. Use `env_prefix` to namespace variables
3. Validate required settings at startup
4. Print loaded configuration (with secrets masked) on startup for debugging

**Warning signs:** "Why isn't my env var being used?" questions during development.

## Code Examples

### Complete BaseAgent Refactor

```python
# backend/agents/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict, TypeVar, Type
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential_jitter

from core.config import settings
from core.logging import get_logger
from llm.factory import create_llm
from utils.token_tracker import TokenTracker

logger = get_logger(__name__)

T = TypeVar("T", bound=BaseModel)

class BaseAgent(ABC):
    """Production-ready Agent base class with LLM abstraction."""

    def __init__(
        self,
        name: str,
        role: str,
        tracker: TokenTracker | None = None,
        llm_provider: str | None = None,
    ):
        self.name = name
        self.role = role
        self.tracker = tracker or TokenTracker()
        self.llm = create_llm(provider=llm_provider)
        self.logger = get_logger(f"agents.{name}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential_jitter(initial=1, max=60),
        reraise=True,
    )
    def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000,
    ) -> str:
        """Call LLM with retry logic."""
        if not self.tracker.check_budget():
            raise TokenBudgetExceeded("Token budget exhausted")

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        self.logger.debug(f"Calling LLM for {self.name}", extra={
            "agent": self.name,
            "max_tokens": max_tokens,
        })

        response = self.llm.invoke(messages)
        content = response.content

        # Track token usage if available
        if hasattr(response, "usage_metadata"):
            self.tracker.record_tokens(
                input_tokens=response.usage_metadata.get("input_tokens", 0),
                output_tokens=response.usage_metadata.get("output_tokens", 0),
            )

        return content

    def _call_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: Type[T],
        max_tokens: int = 2000,
    ) -> T:
        """Call LLM with structured output validation."""
        if not self.tracker.check_budget():
            raise TokenBudgetExceeded("Token budget exhausted")

        # Create structured LLM
        structured_llm = self.llm.with_structured_output(
            output_schema,
            method="json_mode",
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        self.logger.debug(f"Calling structured LLM for {self.name}", extra={
            "agent": self.name,
            "schema": output_schema.__name__,
        })

        try:
            result = structured_llm.invoke(messages)
            return result
        except ValidationError as e:
            self.logger.error(f"Structured output validation failed: {e}")
            raise AgentException(f"Failed to validate LLM output: {e}") from e

    @abstractmethod
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent task, return state update."""
        pass
```

### LLM Factory Implementation

```python
# backend/llm/factory.py
from langchain.chat_models import init_chat_model
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

PROVIDER_MAP = {
    "ollama": ChatOllama,
    "openai": ChatOpenAI,
    "deepseek": ChatOpenAI,  # OpenAI-compatible
}

def create_llm(provider: str | None = None, **kwargs):
    """Create LLM instance for specified provider.
    
    Args:
        provider: One of "ollama", "openai", "deepseek", "anthropic"
        **kwargs: Additional parameters passed to LLM constructor
    
    Returns:
        BaseChatModel instance
    """
    provider = (provider or settings.llm_provider).lower()
    
    logger.info(f"Creating LLM for provider: {provider}")

    if provider == "ollama":
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_url,
            temperature=kwargs.get("temperature", 0.3),
            timeout=settings.llm_timeout,
        )
    
    elif provider == "openai":
        api_key = settings.openai_api_key.get_secret_value()
        if not api_key:
            raise ValueError("OpenAI API key not configured")
        return ChatOpenAI(
            model=kwargs.get("model", settings.openai_model),
            api_key=api_key,
            temperature=kwargs.get("temperature", 0.3),
            timeout=settings.llm_timeout,
            max_retries=0,  # We handle retries ourselves
        )
    
    elif provider == "deepseek":
        api_key = settings.deepseek_api_key.get_secret_value()
        if not api_key:
            raise ValueError("DeepSeek API key not configured")
        return ChatOpenAI(
            model=kwargs.get("model", settings.deepseek_model),
            api_key=api_key,
            base_url="https://api.deepseek.com",
            temperature=kwargs.get("temperature", 0.3),
            timeout=settings.llm_timeout,
            max_retries=0,
        )
    
    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        api_key = settings.anthropic_api_key.get_secret_value()
        if not api_key:
            raise ValueError("Anthropic API key not configured")
        return ChatAnthropic(
            model=kwargs.get("model", settings.anthropic_model),
            api_key=api_key,
            temperature=kwargs.get("temperature", 0.3),
            timeout=settings.llm_timeout,
            max_retries=0,
        )
    
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")
```

### Structured Output Schema Example

```python
# backend/agents/schemas.py
from pydantic import BaseModel, Field
from typing import Literal, List

class RiskFactor(BaseModel):
    """Individual risk factor."""
    category: Literal["financial", "operational", "market", "regulatory"] = Field(
        description="风险类别"
    )
    description: str = Field(description="风险描述", max_length=200)
    severity: Literal["low", "medium", "high"] = Field(description="严重程度")

class FundamentalAnalysisOutput(BaseModel):
    """Structured output for fundamental analysis agent."""
    
    revenue_analysis: str = Field(
        description="营收增长分析，包含同比环比变化",
        max_length=300
    )
    profit_quality: str = Field(
        description="盈利质量评估，关注扣非净利润",
        max_length=300
    )
    valuation_assessment: str = Field(
        description="估值合理性判断，PE/PB/PS分析",
        max_length=300
    )
    risk_factors: List[RiskFactor] = Field(
        description="核心风险点列表，2-5条",
        min_length=2,
        max_length=5
    )
    overall_rating: Literal["bullish", "neutral", "bearish"] = Field(
        description="整体评级：看多/中性/看空"
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="置信度评分 0-1，基于数据完整度"
    )
    key_metrics: dict = Field(
        default_factory=dict,
        description="关键财务指标原始数据"
    )
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Subprocess curl calls | LangChain ChatModel interface | 2024 | Better error handling, streaming, async support |
| Raw text parsing | Pydantic structured output | 2024 | Type safety, validation, IDE support |
| Manual retry loops | tenacity decorators | 2023 | Cleaner code, battle-tested patterns |
| os.environ.get() | pydantic-settings | 2023 | Validation, type safety, .env support |
| print() debugging | structlog/json logging | 2023 | Production observability, log aggregation |
| Single provider | init_chat_model abstraction | 2024 | Runtime provider switching, testing flexibility |

**Deprecated/outdated:**
- Direct API calls without abstraction: Use LangChain's unified interface
- JSON Schema dicts for structured output: Use Pydantic models for better DX
- Manual exponential backoff: Use tenacity's `wait_exponential_jitter`
- python-dotenv alone: Use pydantic-settings for validation

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | DeepSeek API is OpenAI-compatible | Standard Stack | If DeepSeek changes their API format, the OpenAI client may break. Mitigation: Use official DeepSeek SDK if available. |
| A2 | Ollama supports JSON mode for structured output | Architecture Patterns | If local model doesn't support JSON mode, structured output may fail. Mitigation: Fallback to function calling or manual parsing. |
| A3 | structlog/loguru are preferred over stdlib logging | Standard Stack | Team may prefer stdlib logging. Mitigation: stdlib logging works fine, just less feature-rich. |
| A4 | 3 retries with exponential backoff is appropriate | Code Examples | Different providers have different rate limits. May need per-provider retry configs. |

## Open Questions (RESOLVED)

1. **DeepSeek API compatibility** (RESOLVED)
   - Resolution: DeepSeek uses OpenAI-compatible API. Plan 01-01 uses `ChatOpenAI` with `base_url="https://api.deepseek.com"` which is the standard pattern. Function calling and JSON mode support will be validated during Plan 01-02 execution with fallback to manual parsing if needed.

2. **Ollama model capabilities for structured output** (RESOLVED)
   - Resolution: Plan 01-02 implements dual-mode structured output — uses `with_structured_output(method="json_mode")` for capable models, with automatic fallback to regex/manual parsing if JSON mode fails. All agents have try/except fallback to text mode.

3. **Token tracking with cloud providers** (RESOLVED)
   - Resolution: Plan 01-01 Task 3 implements fallback token estimation when `usage_metadata` is unavailable. BaseAgent checks `hasattr(response, "usage_metadata")` and falls back to tiktoken-based text estimation. This covers all providers including Ollama and DeepSeek.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.11+ | All | ✓ | 3.11+ | — |
| FastAPI | API layer | ✓ | 0.128.8 | — |
| Pydantic | Validation | ✓ | 2.12.5 | — |
| LangChain | LLM abstraction | ✗ | — | Install via pip |
| langchain-ollama | Ollama support | ✗ | — | Install via pip |
| langchain-openai | OpenAI/DeepSeek | ✗ | — | Install via pip |
| pydantic-settings | Config management | ✗ | — | Install via pip |
| tenacity | Retry logic | ✓ | 9.1.2 | — |
| Ollama service | Local LLM | ? | — | Use cloud provider |
| PostgreSQL | Persistence | ✓ | 15+ | SQLite for dev |
| Redis | Caching | ✓ | 7+ | In-memory for dev |

**Missing dependencies with no fallback:**
- LangChain and provider packages must be installed

**Missing dependencies with fallback:**
- Ollama service can be replaced with cloud providers during development
- Redis can use in-memory cache for local development

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | No | No user auth in v1 |
| V3 Session Management | No | No sessions in v1 |
| V4 Access Control | No | No authorization in v1 |
| V5 Input Validation | Yes | Pydantic models for all inputs |
| V6 Cryptography | Yes | SecretStr for API keys, HTTPS for APIs |
| V7 Error Handling | Yes | Custom exception handlers, no stack traces in production |
| V8 Data Protection | Yes | API keys in env vars, not code |

### Known Threat Patterns for LLM Applications

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Prompt injection | Tampering | Input validation, system prompt hardening |
| Model denial of service | Denial of Service | Rate limiting, token budgets, timeouts |
| Sensitive data in logs | Information Disclosure | SecretStr, log redaction |
| API key exposure | Information Disclosure | Environment variables, never commit secrets |
| LLM output injection | Tampering | Structured output validation, schema enforcement |

## Sources

### Primary (HIGH confidence)
- Context7 LangChain docs (/websites/langchain_oss_python_langchain) — init_chat_model, with_structured_output, ChatOllama
- Context7 Pydantic docs (/pydantic/pydantic) — model_validate_json, BaseModel patterns
- Context7 pydantic-settings docs — BaseSettings, SettingsConfigDict, SecretStr
- pip registry — Package versions verified: langchain 0.3.28, pydantic 2.12.5, tenacity 9.1.2, pydantic-settings 2.11.0

### Secondary (MEDIUM confidence)
- Current codebase analysis — fa-agents/backend structure, existing BaseAgent implementation
- FastAPI documentation patterns — Exception handlers, lifespan events
- tenacity documentation — Retry decorator patterns

### Tertiary (LOW confidence)
- DeepSeek API compatibility claims — Should be verified with actual API testing
- Ollama JSON mode support for specific models — Should be tested with target models

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — All packages verified via pip registry, patterns from Context7 docs
- Architecture: HIGH — LangChain patterns are well-established, current codebase provides foundation
- Pitfalls: MEDIUM-HIGH — Based on common LLM integration issues, some project-specific risks may exist

**Research date:** 2026-04-23
**Valid until:** 2026-05-23 (30 days for stable packages, re-check LangChain versions monthly)
