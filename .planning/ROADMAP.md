# Roadmap: FA Agents

## Overview

FA Agents v1 completes the "input stock code → output research report" loop by hardening the MVP foundation, adding data resilience, enhancing the API, and delivering a web interface. This roadmap takes the existing MVP (core multi-agent pipeline) and adds production-ready capabilities to enable reliable, scalable research analysis.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [ ] **Phase 1: Foundation Hardening** - LLM abstraction, structured output, and error handling
- [ ] **Phase 2: Data Resilience** - Redis caching, data quality, and retry logic
- [ ] **Phase 3: API Enhancement** - Async processing, report download, and pagination
- [ ] **Phase 4: Web Interface** - Streamlit frontend for stock input and report viewing

## Phase Details

### Phase 1: Foundation Hardening
**Goal**: Agent infrastructure is production-ready with configurable LLM providers, validated outputs, and robust error handling
**Depends on**: Nothing (first phase)
**Requirements**: AGENT-03, AGENT-04, AGENT-05, DEV-03, DEV-04
**Success Criteria** (what must be TRUE):
  1. User can switch between Ollama (local) and cloud LLM providers via configuration
  2. Agent responses are validated against structured schemas before use
  3. Failed LLM calls automatically retry with exponential backoff
  4. System gracefully handles errors with clear logging for debugging
  5. All configuration is environment-based and documented
**Plans**: TBD

### Phase 2: Data Resilience
**Goal**: Data layer is resilient with caching, quality indicators, and automatic fallback handling
**Depends on**: Phase 1
**Requirements**: DATA-03, DATA-04, DATA-05, DATA-06
**Success Criteria** (what must be TRUE):
  1. All fetched data displays freshness timestamps to users
  2. Frequently accessed data is served from Redis cache with configurable TTL
  3. Data API failures trigger automatic retry and circuit breaker protection
  4. Each data point has a quality score indicating reliability
  5. System falls back to alternative data sources when primary fails
**Plans**: TBD

### Phase 3: API Enhancement
**Goal**: API supports async processing, report downloads, and efficient task management
**Depends on**: Phase 2
**Requirements**: API-05, API-06, API-07, DEV-02
**Success Criteria** (what must be TRUE):
  1. Research tasks execute asynchronously without blocking the API
  2. User can download generated reports as Markdown files
  3. Task list endpoint supports pagination for large result sets
  4. Comprehensive test suite covers unit and integration scenarios
  5. API returns clear status updates for long-running tasks
**Plans**: TBD

### Phase 4: Web Interface
**Goal**: Users can interact with the system through a web UI for stock input and report viewing
**Depends on**: Phase 3
**Requirements**: UI-01, UI-02, UI-03, UI-04
**Success Criteria** (what must be TRUE):
  1. User can input a stock code through a web form
  2. User can view real-time research task status updates
  3. User can view rendered Markdown reports in the browser
  4. User can download reports directly from the web interface
  5. Web UI is accessible without API client knowledge
**Plans**: TBD
**UI hint**: yes

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation Hardening | 0/TBD | Not started | - |
| 2. Data Resilience | 0/TBD | Not started | - |
| 3. API Enhancement | 0/TBD | Not started | - |
| 4. Web Interface | 0/TBD | Not started | - |
