# Architecture Research: Multi-Agent Financial Analysis System

**Project:** FA Agents - 一二级市场一体化投研Agent  
**Researched:** 2026-04-23  
**Confidence:** HIGH (based on Context7 LangGraph docs + current system analysis)

---

## Executive Summary

Multi-agent financial analysis systems typically follow one of three architectural patterns: **Sequential Pipeline** (current MVP), **Supervisor-Worker**, or **Network/Collaborative**. For financial analysis specifically, the **Sequential Pipeline with Conditional Branching** is the industry standard because:

1. Financial analysis has inherent dependencies (fundamental data must be fetched before analysis)
2. Regulatory compliance requires traceability (sequential = auditable)
3. Report generation needs consolidated outputs from all upstream agents

**Recommendation:** Evolve from current simple sequential to **Sequential with Parallel Data Fetching + Supervisor Pattern for Quality Control**. This maintains auditability while improving performance.

---

## 1. Agent Architecture Patterns

### Pattern 1: Sequential Pipeline (Current Implementation)

**What it is:** Agents execute in a fixed order, each passing state to the next.

```
Router → Fundamental → Sentiment → Strategist → Report
```

**Best for:**
- Workflows with clear data dependencies
- Regulatory/compliance-sensitive domains (finance, healthcare)
- MVP and early-stage products

**Tradeoffs:**
| Pros | Cons |
|------|------|
| Simple to understand and debug | Slower (no parallelization) |
| Predictable execution | Single point of failure per stage |
| Easy to audit and trace | Cannot adapt to data availability |

**Current System Mapping:**
- RouterAgent: Initialization + data fetching
- FundamentalAgent: Analysis (depends on financial data)
- SentimentAgent: Analysis (depends on news data)
- StrategistAgent: Synthesis (depends on both analyses)
- ReportGenerator: Output formatting

### Pattern 2: Supervisor-Worker (Recommended Evolution)

**What it is:** A central supervisor agent orchestrates specialized workers, deciding which to call and when.

```
                    ┌→ FundamentalWorker
User → Supervisor → ┼→ SentimentWorker
                    └→ StrategistWorker → Report
```

**Best for:**
- Dynamic task routing based on input
- Quality control gates between stages
- Future expansion (adding more worker types)

**Implementation in LangGraph:**
```python
from langgraph.graph import StateGraph, END
from langgraph_supervisor import create_supervisor

# Workers are independent agents
fundamental_worker = create_fundamental_agent()
sentiment_worker = create_sentiment_agent()

# Supervisor decides routing
supervisor = create_supervisor(
    [fundamental_worker, sentiment_worker],
    model=llm,
)
```

**When to migrate:**
- When adding 3+ new agent types (e.g., IPO analysis, technical analysis)
- When needing dynamic routing (e.g., skip sentiment for certain stocks)
- When implementing quality gates (e.g., "re-do fundamental if data quality low")

### Pattern 3: Network/Collaborative

**What it is:** Agents communicate via shared message bus, no central orchestrator.

**Best for:**
- Brainstorming/multi-perspective analysis
- Research systems where agents debate
- Highly dynamic, exploratory tasks

**Not recommended for FA Agents because:**
- Financial analysis requires structured, reproducible outputs
- Hard to guarantee report completeness
- Difficult to debug and audit

---

## 2. Orchestration Strategies

### Current: Simple Sequential

```python
# Current implementation
workflow.add_edge("router", "fundamental")
workflow.add_edge("fundamental", "sentiment")
workflow.add_edge("sentiment", "strategist")
workflow.add_edge("strategist", "report")
```

### Recommended: Parallel Data Fetching + Sequential Analysis

```python
# Optimized for financial analysis
workflow.add_edge("router", ["fetch_fundamental", "fetch_sentiment"])  # Parallel
workflow.add_edge("fetch_fundamental", "analyze_fundamental")
workflow.add_edge("fetch_sentiment", "analyze_sentiment")
workflow.add_edge(["analyze_fundamental", "analyze_sentiment"], "strategist")  # Join
workflow.add_edge("strategist", "report")
```

**Why this matters for financial data:**
- Data fetching (API calls to Akshare/Tushare) is I/O bound and slow
- Analysis is CPU/LLM bound
- Parallel fetching can reduce total time by 30-50%

### LangGraph Best Practices (from Context7)

1. **Use Checkpointers for Production**
   ```python
   from langgraph.checkpoint.sqlite import SqliteSaver
   checkpointer = SqliteSaver.from_conn_string(":memory:")
   graph = workflow.compile(checkpointer=checkpointer)
   ```
   - Enables fault tolerance (resume from failure)
   - Supports "time travel" debugging
   - Required for multi-user concurrency

2. **State Management Patterns**
   - Use `TypedDict` for state (current: correct)
   - Keep state flat (avoid nested objects)
   - Each node returns partial state updates only

3. **Concurrency Strategies** (from LangGraph docs)
   - **Reject:** Block new requests while one is running (current implicit behavior)
   - **Enqueue:** Queue requests, process sequentially
   - **Interrupt:** Cancel current, start new
   - **Rollback:** Delete current, start new

   **Recommendation for v1:** Implement explicit **Enqueue** strategy with Redis-backed task queue.

---

## 3. Data Flow Design

### Current Data Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Router    │────→│ Fundamental │────→│  Sentiment  │
│             │     │             │     │             │
│ - stock_code│     │ - financial │     │ - news_data │
│ - task_id   │     │ - analysis  │     │ - analysis  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                                │
                       ┌─────────────┐         │
                       │   Report    │←────────┘
                       │             │     ┌─────────────┐
                       │ - markdown  │←────│  Strategist │
                       └─────────────┘     │             │
                                           │ - bull_view │
                                           │ - bear_view │
                                           │ - conclusion│
                                           └─────────────┘
```

### Recommended Data Flow (v1)

```
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│  POST /research/stock ──→ Task Queue (Redis/Celery)          │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                   Graph Orchestrator                         │
│  ┌──────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Router  │  │Data Fetchers │  │   Analysts   │          │
│  │          │──→├─Fundamental │──→├─Fundamental │          │
│  │- validate│  ├─Sentiment    │   ├─Sentiment    │          │
│  │- route   │  ├─Market       │   └──────┬───────┘          │
│  └──────────┘  └──────────────┘          │                  │
│                                          ▼                  │
│                                    ┌──────────┐            │
│                                    │Strategist│            │
│                                    │- debate  │            │
│                                    │- conclude│            │
│                                    └────┬─────┘            │
│                                         │                   │
│                                    ┌────▼─────┐            │
│                                    │ Reporter │            │
│                                    │- generate│            │
│                                    │- format  │            │
│                                    └──────────┘            │
└─────────────────────────────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│                    Persistence Layer                         │
│  PostgreSQL (tasks, reports)  +  Redis (cache, queue)        │
└─────────────────────────────────────────────────────────────┘
```

### State Schema Evolution

**Current (MVP):**
```python
class ResearchState(TypedDict):
    task_id: str
    stock_code: str
    # ... analysis results
    fundamental_analysis: Optional[str]
    sentiment_analysis: Optional[str]
```

**Recommended (v1):**
```python
class ResearchState(TypedDict):
    # Task metadata
    task_id: str
    stock_code: str
    stock_name: str
    task_type: str
    
    # Raw data (fetched in parallel)
    raw_data: Dict[str, Any]  # {financial: {}, news: {}, market: {}}
    data_fetch_status: Dict[str, str]  # {financial: "success", news: "failed"}
    
    # Analysis results
    analyses: Dict[str, str]  # {fundamental: "...", sentiment: "..."}
    analysis_quality: Dict[str, float]  # Quality scores for gating
    
    # Synthesis
    views: Dict[str, str]  # {bull: "...", bear: "...", neutral: "..."}
    final_conclusion: str
    risk_level: str
    
    # Output
    report: str
    report_format: str  # "markdown", "pdf" (future)
    
    # Execution tracking
    status: str
    error: Optional[str]
    checkpoint_id: Optional[str]  # For resumability
```

---

## 4. LLM Provider Abstraction

### Current Implementation (Tightly Coupled to Ollama)

```python
# Current: Direct subprocess call to Ollama
class BaseAgent:
    def _call_llm(self, system_prompt, user_prompt, max_tokens):
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
        }
        result = subprocess.run(["curl", "-s", "-m", "180", ...])
```

**Problems:**
- Cannot switch providers without code changes
- No fallback if Ollama fails
- Hard to test (subprocess dependency)
- No rate limiting or retry logic

### Recommended Architecture: Provider Interface

```python
from abc import ABC, abstractmethod
from typing import Iterator, Optional
from enum import Enum

class LLMProvider(Enum):
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"

class BaseLLMClient(ABC):
    """Abstract LLM client interface"""
    
    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.3,
    ) -> str:
        pass
    
    @abstractmethod
    def health_check(self) -> bool:
        """Check if provider is available"""
        pass

class OllamaClient(BaseLLMClient):
    """Local Ollama provider"""
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url
        self.model = model
        self.session = requests.Session()
    
    def generate(self, system_prompt, user_prompt, **kwargs):
        # Implementation with proper error handling
        pass

class OpenAIClient(BaseLLMClient):
    """OpenAI/DeepSeek provider"""
    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        self.client = openai.OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

class LLMRouter:
    """Routes to available provider with fallback"""
    def __init__(self, providers: List[BaseLLMClient], fallback_order: List[int] = None):
        self.providers = providers
        self.fallback_order = fallback_order or list(range(len(providers)))
    
    def generate(self, **kwargs) -> str:
        for idx in self.fallback_order:
            provider = self.providers[idx]
            if provider.health_check():
                try:
                    return provider.generate(**kwargs)
                except Exception as e:
                    logger.warning(f"Provider {idx} failed: {e}")
                    continue
        raise AllProvidersFailed("No LLM providers available")
```

### Configuration-Driven Provider Selection

```python
# core/config.py
class Settings(BaseSettings):
    # Primary LLM
    llm_provider: str = "ollama"  # ollama, openai, anthropic
    llm_model: str = "gemma4:e4b"
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    
    # Fallback LLM
    fallback_llm_provider: Optional[str] = None
    fallback_llm_model: Optional[str] = None
    
    # Provider-specific settings
    ollama_url: str = "http://localhost:11434"
    openai_api_key: Optional[str] = None
    deepseek_api_key: Optional[str] = None
```

---

## 5. Error Handling & Resilience

### Current State: Minimal Error Handling

Current system has basic try-catch but no systematic resilience patterns.

### Recommended Resilience Patterns

#### 1. Retry with Exponential Backoff

```python
from tenacity import retry, stop_after_attempt, wait_exponential

class DataManager:
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((RequestException, Timeout)),
    )
    def get_financial_data(self, stock_code: str):
        return self.client.get_financial_data(stock_code)
```

#### 2. Circuit Breaker Pattern

```python
from circuitbreaker import circuit

class DataManager:
    @circuit(failure_threshold=5, recovery_timeout=60)
    def get_news(self, stock_code: str):
        # If this fails 5 times, circuit opens for 60s
        return self.client.get_news(stock_code)
```

#### 3. Graceful Degradation

```python
class FundamentalAgent(BaseAgent):
    def run(self, state):
        try:
            financial = self.fetch_financial_data(state["stock_code"])
            analysis = self.analyze(financial)
        except DataFetchError:
            # Degrade: use cached data or simplified analysis
            analysis = self.generate_placeholder_analysis(
                reason="财务数据暂时不可用"
            )
        
        return {"fundamental_analysis": analysis, "data_quality": "partial"}
```

#### 4. Checkpoint-Based Recovery

```python
from langgraph.checkpoint.postgres import PostgresSaver

# Enable persistence
checkpointer = PostgresSaver(conn_string=settings.database_url)
graph = workflow.compile(checkpointer=checkpointer)

# On failure, resume from last checkpoint
config = {"configurable": {"thread_id": task_id}}
result = graph.invoke(initial_state, config=config)
```

### Error Handling Strategy by Layer

| Layer | Strategy | Implementation |
|-------|----------|----------------|
| Data Fetch | Retry + Circuit Breaker | tenacity + circuitbreaker |
| LLM Call | Fallback + Degradation | LLMRouter + placeholder responses |
| Agent Logic | Checkpoint Recovery | LangGraph checkpointer |
| API | Exception Translation | FastAPI exception handlers |

---

## 6. Component Boundaries

### Clear Interface Definitions

```
┌─────────────────────────────────────────────────────────────────┐
│                         API Layer                                │
│  /research/stock, /tasks, /reports                              │
│  Responsibility: HTTP interface, request validation             │
├─────────────────────────────────────────────────────────────────┤
│                      Orchestration Layer                         │
│  LangGraph workflow, state management, checkpointing            │
│  Responsibility: Agent coordination, execution flow             │
├─────────────────────────────────────────────────────────────────┤
│                        Agent Layer                               │
│  Router, Fundamental, Sentiment, Strategist                     │
│  Responsibility: Business logic, LLM interaction                │
├─────────────────────────────────────────────────────────────────┤
│                      Data Access Layer                           │
│  DataManager, Cache, LLM Clients                                │
│  Responsibility: External API abstraction, caching              │
├─────────────────────────────────────────────────────────────────┤
│                     Persistence Layer                            │
│  PostgreSQL, Redis, File Storage                                │
│  Responsibility: Data durability, caching, queuing              │
└─────────────────────────────────────────────────────────────────┘
```

### Component Communication Rules

1. **API Layer → Orchestration:** Passes validated requests, receives async task IDs
2. **Orchestration → Agents:** Passes state dict, receives state updates
3. **Agents → Data Access:** Uses DataManager/LLMClient abstractions
4. **Data Access → Persistence:** Direct DB/cache connections

### Anti-Patterns to Avoid

| Anti-Pattern | Why Bad | Correct Approach |
|--------------|---------|------------------|
| Agents calling API layer | Circular dependency | Agents only interact with Data Access |
| Direct DB access from agents | Leaks persistence details | Use DataManager/Repository pattern |
| LLM calls scattered in agents | No fallback, hard to test | Centralized LLMClient with router |
| State mutations in place | Hard to debug, no time travel | Immutable state updates |

---

## 7. Suggested Build Order

Based on dependency analysis:

### Phase 1: Foundation (Weeks 1-2)
1. **LLM Abstraction Layer**
   - Create BaseLLMClient interface
   - Implement OllamaClient
   - Add LLMRouter with fallback support
   - **Why first:** All agents depend on LLM calls

2. **Enhanced Data Access**
   - Add retry logic to DataManager
   - Implement circuit breaker for external APIs
   - Add Redis caching layer
   - **Why second:** Agents need reliable data

### Phase 2: Orchestration (Weeks 3-4)
3. **Checkpoint Persistence**
   - Add Postgres checkpointer to LangGraph
   - Implement task recovery on failure
   - Add execution tracing
   - **Why third:** Enables reliability features

4. **Parallel Data Fetching**
   - Refactor graph to parallelize data fetching
   - Add join nodes for synchronization
   - **Why fourth:** Performance improvement, depends on checkpointing

### Phase 3: Resilience (Weeks 5-6)
5. **Error Handling & Degradation**
   - Add graceful degradation to agents
   - Implement comprehensive error handling
   - Add monitoring and alerting
   - **Why fifth:** Depends on all previous components

6. **Task Queue**
   - Add Redis-backed task queue
   - Implement enqueue/reject strategies
   - Add background task processing
   - **Why sixth:** Final scalability piece

### Dependency Graph

```
LLM Abstraction ──→ Enhanced Data Access ──→ Checkpoint Persistence
       │                                            │
       └──────────────→ Parallel Fetching ←─────────┘
                              │
                              ▼
                    Error Handling & Degradation
                              │
                              ▼
                         Task Queue
```

---

## Current System Assessment

### What Works Well

1. **Clean Agent Interface:** BaseAgent abstraction is solid
2. **State Management:** TypedDict state is correct approach
3. **Separation of Concerns:** API/Graph/Agents layers are well-separated
4. **Database Schema:** Good foundation for persistence

### What Needs Improvement

| Area | Current | Target | Priority |
|------|---------|--------|----------|
| LLM Calls | Subprocess to Ollama | Abstracted provider interface | HIGH |
| Error Handling | Basic try-catch | Retry + fallback + circuit breaker | HIGH |
| Concurrency | Sequential | Parallel data fetch | MEDIUM |
| Persistence | No checkpoints | Postgres checkpointer | MEDIUM |
| Scalability | Single-process | Task queue + background workers | LOW |

### Migration Path

**Low-Risk Evolution (recommended):**
1. Keep current graph structure
2. Add LLM abstraction behind existing interface
3. Add retry logic to data fetching
4. Add checkpointer for fault tolerance
5. Later: refactor to parallel fetching

**High-Risk Rewrite (avoid):**
- Switching to Supervisor pattern immediately
- Major state schema changes
- Replacing LangGraph with alternative framework

---

## Sources

- [LangGraph Multi-Agent Concepts](https://langchain-ai.github.io/langgraph/concepts/multi_agent/) - HIGH confidence (Context7 verified)
- [LangGraph Persistence & Checkpointing](https://langchain-ai.github.io/langgraph/concepts/persistence/) - HIGH confidence (Context7 verified)
- [LangGraph Supervisor Library](https://github.com/langchain-ai/langgraph-supervisor-py) - HIGH confidence (Context7 verified)
- Current codebase analysis - HIGH confidence (direct inspection)

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Agent Patterns | HIGH | Context7 docs + industry patterns |
| Orchestration | HIGH | LangGraph official documentation |
| Data Flow | HIGH | Based on current system + best practices |
| LLM Abstraction | HIGH | Standard adapter pattern |
| Error Handling | MEDIUM | General patterns, not financial-specific |
| Scalability | MEDIUM | General web architecture patterns |
