# Requirements — FA Agents v1

**Project:** FA Agents — 一二级市场一体化投研Agent平台  
**Version:** v1 (Current Milestone)  
**Last Updated:** 2026-04-23

---

## v1 Requirements

### Core Loop (CORE)

- [x] **CORE-01**: User can submit a stock code to trigger automated research analysis  
  *Status: MVP implemented via `/research/stock` endpoint*
- [x] **CORE-02**: System collects financial data (balance sheet, income statement, cash flow)  
  *Status: MVP implemented via Akshare integration*
- [x] **CORE-03**: System collects market price data (daily prices, recent trends)  
  *Status: MVP implemented*
- [x] **CORE-04**: System collects news and market sentiment data  
  *Status: MVP implemented*
- [x] **CORE-05**: Fundamental analysis Agent generates structured analysis from financial data  
  *Status: MVP implemented*
- [x] **CORE-06**: Sentiment analysis Agent generates structured analysis from news data  
  *Status: MVP implemented*
- [x] **CORE-07**: Strategist Agent synthesizes bull/bear/neutral viewpoints into final conclusion  
  *Status: MVP implemented*
- [x] **CORE-08**: System generates structured Markdown research report  
  *Status: MVP implemented*
- [x] **CORE-09**: User can query research result by task ID  
  *Status: MVP implemented via `/research/result/{task_id}`*
- [x] **CORE-10**: System persists tasks and reports to database  
  *Status: MVP implemented via SQLAlchemy/PostgreSQL*

### Agent Infrastructure (AGENT)

- [x] **AGENT-01**: BaseAgent abstraction with unified LLM invocation interface  
  *Status: MVP implemented*
- [x] **AGENT-02**: Token tracking and budget management across agent chain  
  *Status: MVP implemented*
- [ ] **AGENT-03**: LLM provider abstraction (Ollama + cloud API switchable)  
  *Status: Hardcoded to Ollama, needs abstraction layer*
- [ ] **AGENT-04**: Structured output validation for agent responses  
  *Status: Raw text parsing, no schema validation*
- [ ] **AGENT-05**: Agent retry mechanism on LLM failure  
  *Status: No retry logic*

### Data Layer (DATA)

- [x] **DATA-01**: Akshare integration for A-share market data  
  *Status: MVP implemented*
- [x] **DATA-02**: Tushare integration as fallback data source  
  *Status: Client exists but not wired into DataManager*
- [ ] **DATA-03**: Data freshness indicators on all fetched data  
  *Status: Not implemented*
- [ ] **DATA-04**: Redis caching layer with TTL policies  
  *Status: CacheManager exists but not integrated*
- [ ] **DATA-05**: Retry logic and circuit breakers for data APIs  
  *Status: Not implemented*
- [ ] **DATA-06**: Data quality scoring per data point  
  *Status: Not implemented*

### API & Persistence (API)

- [x] **API-01**: FastAPI HTTP server with CORS  
  *Status: MVP implemented*
- [x] **API-02**: Pydantic request/response validation  
  *Status: MVP implemented*
- [x] **API-03**: Task creation and status tracking endpoints  
  *Status: MVP implemented*
- [x] **API-04**: Report query endpoints  
  *Status: MVP implemented*
- [ ] **API-05**: Async task processing (background tasks / queue)  
  *Status: Synchronous execution only*
- [ ] **API-06**: Report download endpoint (Markdown file)  
  *Status: Not implemented*
- [ ] **API-07**: Task list and pagination  
  *Status: Basic endpoints exist, no pagination*

### Web Interface (UI)

- [ ] **UI-01**: Stock code input form  
  *Status: Not implemented*
- [ ] **UI-02**: Research task status display  
  *Status: Not implemented*
- [ ] **UI-03**: Report viewing interface (Markdown rendering)  
  *Status: Not implemented*
- [ ] **UI-04**: Report download button  
  *Status: Not implemented*

### DevOps & Quality (DEV)

- [x] **DEV-01**: Docker Compose setup (PostgreSQL + Redis)  
  *Status: MVP implemented*
- [ ] **DEV-02**: Comprehensive test suite (unit + integration)  
  *Status: No tests exist*
- [ ] **DEV-03**: Error handling and logging improvements  
  *Status: Basic exception hierarchy exists*
- [ ] **DEV-04**: Configuration management (environment-based)  
  *Status: Basic config exists, needs expansion*

---

## v2 Requirements (Deferred)

### Enhanced Analysis
- Multi-agent debate with consensus building
- Cross-validation logic across analysis types
- Scenario analysis (best/base/worst case)
- Agent thought process visualization

### Professional Output
- PDF report generation with charts
- Scheduled analysis (daily/weekly cron)
- Multi-channel notifications (Feishu/WeCom/Email)
- Historical report archive with search
- Watchlist/portfolio tracking

### Advanced Differentiation
- Primary market agent (VC/PE investment analysis)
- Primary/secondary market linkage analysis
- Knowledge base RAG from historical reports
- Customizable report templates

### SaaS Readiness
- User authentication and authorization
- Subscription tiers and billing
- API rate limiting
- Admin dashboard

---

## Out of Scope

| Item | Reason |
|------|--------|
| Real-time streaming data | v1 focuses on batch research analysis; streaming adds complexity without core value |
| Trading execution / order placement | Regulatory risk; this is research-only tool |
| Social features / community | Diverts from core value; defer to v2+ if needed |
| Mobile app | Web UI sufficient for v1; mobile is v2+ |
| Multi-language support | Chinese market focus; English support is v2+ |

---

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| CORE-01 ~ CORE-10 | 1 | Validated (MVP) |
| AGENT-01 ~ AGENT-02 | 1 | Validated (MVP) |
| AGENT-03 ~ AGENT-05 | 2 | Active |
| DATA-01 ~ DATA-02 | 1 | Validated (MVP) |
| DATA-03 ~ DATA-06 | 2 | Active |
| API-01 ~ API-04 | 1 | Validated (MVP) |
| API-05 ~ API-07 | 2 | Active |
| UI-01 ~ UI-04 | 2 | Active |
| DEV-01 | 1 | Validated (MVP) |
| DEV-02 ~ DEV-04 | 2 | Active |

---

*Last updated: 2026-04-23*
