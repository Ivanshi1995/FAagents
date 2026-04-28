# Roadmap: FA Agents

## Overview

FA Agents v1 completes the "input stock code → output research report" loop by hardening the MVP foundation, adding data resilience, enhancing the API, and delivering a web interface. This roadmap takes the existing MVP (core multi-agent pipeline) and adds production-ready capabilities to enable reliable, scalable research analysis.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Foundation Hardening** - LLM abstraction, structured output, and error handling
- [x] **Phase 2: Data Resilience** - Redis caching, data quality, and retry logic
- [x] **Phase 3: API Enhancement** - Async processing, report download, and pagination
- [x] **Phase 4: Web Interface** - Streamlit frontend for stock input and report viewing
- [x] **Phase 5: Primary Market Research** - IPO and SEO (定增) analysis agents
- [x] **Phase 6: PDF Reports & Visualization** - Professional PDF with charts
- [x] **Phase 7: Frontend V2 Enhancement** - Research type selection and PDF download
- [x] **Phase 8: Valuation Linkage** - Primary/secondary market peer comparison and cross-market pricing
- [x] **Phase 9: Information Processing Cluster** - 7x24 monitoring, signal extraction, cross-validation
- [x] **Phase 10: Deep Research Enhancement** - Earnings forecast, absolute valuation, moat analysis, standardized recommendations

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
**Plans**: 3/3 completed (01-01, 01-02, 01-03)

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
**Plans**: 2/2 completed (02-01, 02-02)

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
**Plans**: 3/3 completed (03-01, 03-02, 03-03)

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
**Plans**: 2/2 completed (04-01, 04-02)
**UI hint**: yes

### Phase 5: Primary Market Research
**Goal**: Extend research capabilities to primary market (IPO and SEO/定增) analysis
**Depends on**: Phase 4
**Requirements**: DATA-07, DATA-08, AGENT-06, AGENT-07, CORE-11, CORE-12, CORE-13
**Success Criteria** (what must be TRUE):
  1. System can fetch IPO pipeline and SEO (定增) plan data
  2. IPO analysis Agent evaluates industry position, fundraising, compliance, and valuation
  3. SEO analysis Agent evaluates purpose, price, dilution impact, and lockup risk
  4. Primary/secondary market valuation linkage analysis is available
  5. API supports creating IPO and SEO research tasks
**Plans**: 3/4 completed (5-01, 5-02, 5-03); 5-04 completed as Phase 8

### Phase 6: PDF Reports & Visualization
**Goal**: Generate professional PDF reports with embedded charts and visualizations
**Depends on**: Phase 5
**Requirements**: UI-05, UI-06, UI-07, CORE-14, CORE-15, CORE-16
**Success Criteria** (what must be TRUE):
  1. System generates price K-line, financial radar, and valuation scatter charts
  2. Markdown reports can be converted to professionally formatted PDF
  3. PDF supports Chinese fonts, headers/footers, and page numbers
  4. Report templates exist for stock, IPO, and SEO research types
  5. Users can download PDF reports from API and frontend
**Plans**: 3/3 completed (6-01, 6-02, 6-03)

### Phase 7: Frontend V2 Enhancement
**Goal**: Streamlit frontend supports primary market research and PDF downloads
**Depends on**: Phase 6
**Requirements**: UI-08, UI-09
**Success Criteria** (what must be TRUE):
  1. Frontend supports selecting research type (stock/IPO/SEO)
  2. IPO and SEO task submission forms are available
  3. Status view displays research type labels
  4. Report view supports PDF download in addition to Markdown
**Plans**: 2/2 completed (7-01, 7-02)

### Phase 8: Valuation Linkage
**Goal**: Compare target stock valuation against peer companies in the same industry, providing cross-market pricing insights for stock, IPO, and SEO research
**Depends on**: Phase 7
**Requirements**: DATA-09, DATA-10, AGENT-08, AGENT-09, CORE-17, CORE-18
**Success Criteria** (what must be TRUE):
  1. System can discover comparable companies by industry classification
  2. Peer valuation metrics (PE, PB, market cap) are fetched and aggregated
  3. Valuation linkage agent generates structured peer comparison analysis
  4. Peer comparison charts (PE-TTM, PB bar charts) render in reports
  5. Valuation linkage section appears in all three report types (stock/IPO/SEO)
**Plans**: 4/4 completed (8-01, 8-02, 8-03, 8-04)

### Phase 10: Deep Research Enhancement
**Goal**: Significantly improve the depth and quality of individual stock research reports by adding earnings forecasting, absolute valuation, qualitative depth analysis, and standardized investment recommendations
**Depends on**: Phase 8
**Requirements**: DATA-11, DATA-12, AGENT-10, AGENT-11, AGENT-12, AGENT-13, CORE-19, CORE-20
**Success Criteria** (what must be TRUE):
  1. Earnings forecast agent generates 3-year forward projections with consensus comparison
  2. Absolute valuation (DCF/DDM) complements existing relative valuation
  3. Deep research agent analyzes moats, competitive landscape, and industry chain
  4. Investment recommendation outputs standardized ratings, target prices, and position sizing
  5. All new capabilities integrate into existing stock/IPO/SEO report templates
**Plans**: 6/6 completed (10-01 through 10-06)
  - 10-01: Data source expansion (East Money APIs for reports, shareholders, consensus)
  - 10-02: Earnings forecast agent
  - 10-03: Absolute valuation pricing agent
  - 10-04: Deep research agent (moats, competitive landscape, industry chain)
  - 10-05: Standardized investment recommendation agent
  - 10-06: Report template upgrades with new sections

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4 → 5 → 6 → 7

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation Hardening | 3/3 | Complete | 2026-04-24 |
| 2. Data Resilience | 2/2 | Complete | 2026-04-24 |
| 3. API Enhancement | 3/3 | Complete | 2026-04-24 |
| 4. Web Interface | 2/2 | Complete | 2026-04-24 |
| 5. Primary Market Research | 3/4 | Complete | 2026-04-26 |
| 6. PDF Reports & Visualization | 3/3 | Complete | 2026-04-26 |
| 7. Frontend V2 Enhancement | 2/2 | Complete | 2026-04-26 |
| 8. Valuation Linkage | 4/4 | Complete | 2026-04-27 |
| 9. Information Processing | - | Deferred | - |
| 10. Deep Research Enhancement | 6/6 | Complete | 2026-04-27 |
