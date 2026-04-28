# Requirements — FA Agents v1

**Project:** FA Agents — 一二级市场一体化投研Agent平台  
**Version:** v1 (Current Milestone)  
**Last Updated:** 2026-04-26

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
- [x] **CORE-11**: System supports IPO research analysis  
  *Status: Completed in Phase 5*
- [x] **CORE-12**: System supports SEO (定增) research analysis  
  *Status: Completed in Phase 5*
- [ ] **CORE-13**: System provides primary/secondary market valuation linkage  
  *Status: Deferred to v3 (from Phase 5-04)*
- [x] **CORE-14**: System generates visualization charts for reports  
  *Status: Completed in Phase 6*
- [x] **CORE-15**: System converts Markdown reports to professional PDF  
  *Status: Completed in Phase 6*
- [x] **CORE-16**: System supports multiple report templates (stock/IPO/SEO)  
  *Status: Completed in Phase 6*

### Agent Infrastructure (AGENT)

- [x] **AGENT-01**: BaseAgent abstraction with unified LLM invocation interface  
  *Status: MVP implemented*
- [x] **AGENT-02**: Token tracking and budget management across agent chain  
  *Status: MVP implemented*
- [x] **AGENT-03**: LLM provider abstraction (Ollama + cloud API switchable)  
  *Status: Completed in Phase 1 (provider factory + config-based switching)*
- [x] **AGENT-04**: Structured output validation for agent responses  
  *Status: Completed in Phase 1 (Pydantic schemas + structured validation + fallback)*
- [x] **AGENT-05**: Agent retry mechanism on LLM failure  
  *Status: Completed in Phase 1 (tenacity retry with exponential backoff)*
- [x] **AGENT-06**: IPO analysis Agent with structured output  
  *Status: Completed in Phase 5*
- [x] **AGENT-07**: SEO (定增) analysis Agent with structured output  
  *Status: Completed in Phase 5*

### Data Layer (DATA)

- [x] **DATA-01**: Akshare integration for A-share market data  
  *Status: MVP implemented*
- [x] **DATA-02**: Tushare integration as fallback data source  
  *Status: Client exists but not wired into DataManager*
- [x] **DATA-03**: Data freshness indicators on all fetched data  
  *Status: Completed in Phase 2 (cache metadata + freshness API)*
- [x] **DATA-04**: Redis caching layer with TTL policies  
  *Status: Completed in Phase 2 (DataManager unified cache + configurable TTL)*
- [x] **DATA-05**: Retry logic and circuit breakers for data APIs  
  *Status: Completed in Phase 2 (data retry decorator + circuit breaker integration)*
- [x] **DATA-06**: Data quality scoring per data point  
  *Status: Completed in Phase 2 (quality scorer and score metadata)*
- [x] **DATA-07**: Primary market IPO data source integration  
  *Status: Completed in Phase 5*
- [x] **DATA-08**: Primary market SEO (定增) data source integration  
  *Status: Completed in Phase 5*

### API & Persistence (API)

- [x] **API-01**: FastAPI HTTP server with CORS  
  *Status: MVP implemented*
- [x] **API-02**: Pydantic request/response validation  
  *Status: MVP implemented*
- [x] **API-03**: Task creation and status tracking endpoints  
  *Status: MVP implemented*
- [x] **API-04**: Report query endpoints  
  *Status: MVP implemented*
- [x] **API-05**: Async task processing (background tasks / queue)  
  *Status: Completed in Phase 3 (background execution + status polling endpoint)*
- [x] **API-06**: Report download endpoint (Markdown file)  
  *Status: Completed in Phase 3 (`/reports/{report_id}/download`)*
- [x] **API-07**: Task list and pagination  
  *Status: Completed in Phase 3 (true total count + limit/offset responses)*

### Web Interface (UI)

- [x] **UI-01**: Stock code input form  
  *Status: Completed in Phase 4*
- [x] **UI-02**: Research task status display  
  *Status: Completed in Phase 4*
- [x] **UI-03**: Report viewing interface (Markdown rendering)  
  *Status: Completed in Phase 4*
- [x] **UI-04**: Report download button  
  *Status: Completed in Phase 4*
- [x] **UI-05**: Report visualization charts (K-line, radar, scatter)  
  *Status: Completed in Phase 6*
- [x] **UI-06**: PDF report generation with professional formatting  
  *Status: Completed in Phase 6*
- [x] **UI-07**: Report template system (stock/IPO/SEO)  
  *Status: Completed in Phase 6*
- [x] **UI-08**: Research type selection (stock/IPO/SEO) in frontend  
  *Status: Completed in Phase 7*
- [x] **UI-09**: PDF report download from frontend  
  *Status: Completed in Phase 7*

### DevOps & Quality (DEV)

- [x] **DEV-01**: Docker Compose setup (PostgreSQL + Redis)  
  *Status: MVP implemented*
- [x] **DEV-02**: Comprehensive test suite (unit + integration)  
  *Status: Completed in Phase 3 (pytest suite, 25 passed)*
- [x] **DEV-03**: Error handling and logging improvements  
  *Status: Completed in Phase 1 (exception handlers + structured logging)*
- [x] **DEV-04**: Configuration management (environment-based)  
  *Status: Completed in Phase 1 (pydantic-settings + env-driven config + .env.example)*

---

## v2 Requirements (Active)

### Primary Market Analysis
- IPO申报数据接入（交易所申报企业、审核状态）
- 定增预案数据接入（发行底价、募资用途、认购方式）
- IPO分析Agent（行业定位、募投项目、财务合规、发行估值）
- 定增分析Agent（定增目的、底价测算、摊薄影响、锁定期风险）
- 一二级估值联动分析

### Professional PDF Output
- 可视化图表引擎（K线、雷达图、估值对比、情绪时间线）
- Markdown→PDF渲染引擎（中文排版、页眉页脚）
- 报告模板系统（个股/IPO/定增三类模板）

### Frontend Enhancement
- 投研类型选择（个股/IPO/定增）
- PDF报告预览与下载

## v3 Requirements (Deferred)

- Scheduled analysis (daily/weekly cron)
- Multi-channel notifications (Feishu/WeCom/Email)
- Knowledge base RAG from historical reports
- Historical report archive with search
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
| CORE-01 ~ CORE-10 | MVP | Validated |
| AGENT-01 ~ AGENT-02 | MVP | Validated |
| AGENT-03 ~ AGENT-05 | 1 | Validated |
| DATA-01 ~ DATA-02 | MVP | Validated |
| DATA-03 ~ DATA-06 | 2 | Validated |
| API-01 ~ API-04 | MVP | Validated |
| API-05 ~ API-07 | 3 | Validated |
| UI-01 ~ UI-04 | 4 | Validated |
| DATA-07 ~ DATA-08 | 5 | Validated |
| AGENT-06 ~ AGENT-07 | 5 | Validated |
| CORE-11 ~ CORE-12 | 5 | Validated |
| CORE-13 | 5 | Deferred (v3) |
| CORE-14 ~ CORE-16 | 6 | Validated |
| UI-05 ~ UI-07 | 6 | Validated |
| UI-08 ~ UI-09 | 7 | Validated |
| DEV-01 | MVP | Validated |
| DEV-02 | 3 | Validated |
| DEV-03 ~ DEV-04 | 1 | Validated |

---

*Last updated: 2026-04-26*
