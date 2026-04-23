# Features Research: Financial Research Analysis Platform

**Domain:** A-share Stock Research Analysis Platform (China Market)  
**Researched:** 2026-04-23  
**Confidence:** MEDIUM (Web search + Product design doc analysis)

---

## Executive Summary

Based on analysis of institutional financial research platforms (Bloomberg Terminal, Wind/万得, 同花顺iFinD), AI-native research tools, and the TradingAgents framework, financial research platforms have evolved from data aggregation to intelligent analysis systems.

**Key Insights:**
- **Table stakes** are increasingly sophisticated — users now expect AI-powered analysis, not just raw data
- **Differentiation** comes from multi-agent reasoning, debate mechanisms, and cross-market (primary/secondary) linkage analysis
- **Anti-features** include black-box recommendations, unverified data claims, and compliance-risk features like specific buy/sell price suggestions

**Feature Count by Category:**
| Category | Table Stakes | Differentiators | Anti-Features |
|----------|-------------|-----------------|---------------|
| Data Collection | 6 | 3 | 2 |
| Analysis | 8 | 5 | 3 |
| Report Features | 4 | 4 | 1 |
| User Experience | 5 | 3 | 2 |
| Operational | 4 | 3 | 1 |

---

## 1. Data Collection Features

### Table Stakes (Must Have)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Real-time Price Data** | Users expect current market prices | Low | A-share L1/L2行情 via Tushare/Akshare |
| **Historical Price Data** | Technical analysis requires history | Low | At least 5 years of OHLCV data |
| **Financial Statements** | Fundamental analysis foundation | Medium | 三大表: Balance Sheet, Income Statement, Cash Flow |
| **Company Announcements** | Material events impact analysis | Medium | 公告, 财报, 重大事项披露 |
| **News & Media Coverage** | Market sentiment input | Medium | 财经新闻, 研报, 社交媒体 |
| **Basic Market Statistics** | Context for analysis | Low | PE/PB ratios, sector indices, turnover |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Multi-source Data Fusion** | Cross-validation improves accuracy | High | Tushare + Akshare + 东方财富交叉验证 |
| **Incremental Data Sync** | Real-time updates without full refresh | Medium | Delta sync reduces bandwidth and storage |
| **Alternative Data Integration** | Edge in sentiment analysis | High | 龙虎榜, 资金流向, 融资融券数据 |

### Anti-Features (Deliberately NOT Build)

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Real-time Tick-by-Tick Data** | High cost, low value for research | Use 1-minute or 5-minute aggregated data |
| **Alternative Data (Satellite/IoT)** | Excessive complexity for v1 | Focus on proven financial data sources |

---

## 2. Analysis Features

### Table Stakes (Must Have)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Fundamental Analysis** | Core valuation capability | Medium | Financial ratios, growth metrics, profitability |
| **Technical Indicators** | Price pattern recognition | Low | MA, MACD, RSI, KDJ, Bollinger Bands |
| **Peer Comparison** | Relative valuation context | Medium | Same-sector company comparisons |
| **Basic Sentiment Scoring** | Market mood assessment | Medium | News sentiment polarity (+/-) |
| **Risk Metrics** | Downside protection awareness | Medium | Volatility, beta, max drawdown |
| **Valuation Models** | Price target estimation | High | DCF, PE/PB multiples, EV/EBITDA |
| **Financial Health Scoring** | Bankruptcy/distress signals | Medium | Altman Z-score, interest coverage |
| **Earnings Quality Analysis** | Accounting red flags | High | Accruals analysis, cash flow vs earnings |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Multi-Agent Debate System** | Reduces AI bias through adversarial reasoning | High | Bull/Bear/Neutral agents debate conclusions |
| **Cross-Validation Logic** | Multiple analysis paths converge | High | Fundamental + Technical + Sentiment alignment check |
| **Scenario Analysis** | Stress-test assumptions | Medium | Best/base/worst case projections |
| **Primary/Secondary Market Linkage** | Unique China market insight | Very High | 一级市场融资热度 → 二级市场板块映射 |
| **Explainable Reasoning Chain** | Trust through transparency | Medium | Show how conclusion was reached step-by-step |

### Anti-Features (Deliberately NOT Build)

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Specific Buy/Sell Price Recommendations** | Compliance risk (投资咨询牌照) | Provide "valuation range" and "risk assessment" |
| **Guaranteed Return Predictions** | Misleading and non-compliant | Use probabilistic language ("likely", "risk-adjusted") |
| **Black-box AI Predictions** | No trust without explainability | Always show reasoning chain and data sources |

---

## 3. Report Features

### Table Stakes (Must Have)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Structured Markdown Reports** | Readable, portable format | Low | Standard sections: Summary, Analysis, Conclusion |
| **Data Source Citations** | Verifiability | Low | Every claim linked to source |
| **Risk Disclaimers** | Compliance requirement | Low | Standard investment risk warnings |
| **Historical Report Archive** | Track record and audit | Medium | Database storage with search/retrieval |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Multi-Viewpoint Summary** | Balanced perspective | Medium | Bull case vs Bear case side-by-side |
| **Interactive Report Elements** | Deeper exploration | Medium | Expandable sections, linked data |
| **Customizable Report Templates** | User-specific needs | Medium | Industry-specific formats, length preferences |
| **PDF Generation with Charts** | Professional presentation | High | Requires visualization + typesetting engine |

### Anti-Features (Deliberately NOT Build)

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Automated Trading Signals** | Regulatory complexity | Focus on research, not execution |

---

## 4. User Experience Features

### Table Stakes (Must Have)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Stock Code Input** | Primary interaction method | Low | 6-digit A-share codes, auto-complete |
| **Analysis Progress Indicator** | Visibility into processing | Low | Show which agents are running |
| **Error Handling & Retry** | Graceful failure recovery | Medium | Clear error messages, automatic retry |
| **Report Viewing Interface** | Read generated reports | Low | Markdown rendering, basic navigation |
| **Report Download** | Offline access | Low | Markdown/JSON export |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Agent Thought Process Visualization** | Transparency and trust | Medium | Show agent reasoning steps in real-time |
| **Multi-Modal Input** | Flexibility | Medium | Natural language queries ("分析茅台") |
| **Watchlist/Portfolio Tracking** | Ongoing monitoring | Medium | Save stocks for regular re-analysis |

### Anti-Features (Deliberately NOT Build)

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Complex Portfolio Management** | Scope creep beyond research | Focus on single-stock analysis first |
| **Social/Community Features** | Distraction from core value | Defer to later versions if needed |

---

## 5. Operational Features

### Table Stakes (Must Have)

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Task Queue Management** | Handle concurrent requests | Medium | Celery/Redis-based async processing |
| **Basic Logging** | Debugging and audit | Low | Structured logs for troubleshooting |
| **Configuration Management** | Environment flexibility | Low | LLM provider selection, data source config |
| **Health Check Endpoint** | Deployment monitoring | Low | /health endpoint for container orchestration |

### Differentiators (Competitive Advantage)

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **Scheduled Analysis (Cron)** | Automated monitoring | Medium | Daily/weekly batch report generation |
| **Multi-Channel Notifications** | Timely delivery | Medium | 飞书/企微/Email integration |
| **Token Usage Monitoring** | Cost control | Medium | Per-task, per-agent cost tracking |

### Anti-Features (Deliberately NOT Build)

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Complex RBAC/User Management** | Premature for v1 | Single-user or simple API key auth |

---

## 6. Anti-Features Summary

Features to explicitly NOT build in v1:

| Anti-Feature | Category | Why Avoid |
|--------------|----------|-----------|
| Real-time tick data | Data | High cost, low research value |
| Alternative data (satellite/IoT) | Data | Complexity exceeds value |
| Specific buy/sell recommendations | Analysis | Compliance risk (投资咨询牌照 requirement) |
| Guaranteed return predictions | Analysis | Misleading and non-compliant |
| Black-box AI without explanation | Analysis | No user trust |
| Automated trading execution | Report | Regulatory complexity, scope creep |
| Complex portfolio management | UX | Focus on single-stock analysis |
| Social/community features | UX | Distraction from core value |
| Complex RBAC/user management | Ops | Premature for v1 |

---

## 7. Feature Dependencies

```
Fundamental Analysis
    └── Financial Statements (Data)
    └── Peer Comparison (Data)

Technical Analysis
    └── Historical Price Data (Data)
    └── Real-time Price Data (Data)

Sentiment Analysis
    └── News & Media Coverage (Data)
    └── Alternative Data (Data)

Multi-Agent Debate
    └── Fundamental Analysis (Analysis)
    └── Technical Analysis (Analysis)
    └── Sentiment Analysis (Analysis)

Report Generation
    └── Multi-Agent Debate (Analysis)
    └── Data Source Citations (Data)

PDF Generation
    └── Report Generation (Report)
    └── Visualization Engine (Infrastructure)

Scheduled Analysis
    └── Report Generation (Report)
    └── Task Queue Management (Ops)

Multi-Channel Notifications
    └── Scheduled Analysis (Ops)
    └── Report Generation (Report)
```

---

## 8. Recommendations for v1

### MVP (Current State → v1)

**Must Complete:**
1. **Data Collection** - Tushare/Akshare integration with caching
2. **Fundamental Agent** - Financial statement analysis, ratio calculation
3. **Sentiment Agent** - News sentiment scoring
4. **Strategist Agent** - Multi-viewpoint synthesis (lightweight debate)
5. **Markdown Report** - Structured output with citations
6. **Basic Web UI** - Stock input, progress tracking, report viewing

**Priority Rationale:** These form the "input stock code → output research report" core loop that validates product-market fit.

### v1 → v2 Progression

**Phase 2 (Next):**
1. **Enhanced Debate System** - True multi-agent debate with consensus building
2. **PDF Generation** - Professional formatting with charts
3. **Scheduled Tasks** - Daily/weekly automated reports
4. **Notification Integration** - 飞书/企微推送

**Phase 3 (Later):**
1. **Primary Market Agent** - VC/PE investment analysis
2. **Linkage Analysis** - Primary/secondary market correlation
3. **Knowledge Base RAG** - Historical report retrieval and learning

### Complexity vs Value Matrix

| Feature | Complexity | User Value | Recommendation |
|---------|-----------|------------|----------------|
| Real-time Price Data | Low | High | v1 Must |
| Fundamental Analysis | Medium | High | v1 Must |
| Multi-Agent Debate | High | High | v1 Should |
| PDF Generation | Medium | Medium | v2 |
| Scheduled Analysis | Medium | Medium | v2 |
| Primary Market Analysis | High | Medium | v2/v3 |
| Linkage Analysis | Very High | High | v3 (Differentiator) |
| Token Monitoring | Medium | Low (Dev) | v1 Nice-to-have |

---

## 9. Competitive Benchmark

### vs. Traditional Terminals (Wind/同花顺/iFinD)

| Dimension | Traditional Terminals | This Platform |
|-----------|----------------------|---------------|
| Data Breadth | Very High (comprehensive) | Medium (focused) |
| Analysis Depth | Manual (user-driven) | Automated (AI-driven) |
| Report Generation | Template-based | AI-generated |
| Multi-viewpoint | User must synthesize | Built-in debate |
| Cost | High (licensing) | Low (open source) |

### vs. AI Research Tools (TradingAgents, etc.)

| Dimension | TradingAgents | This Platform |
|-----------|---------------|---------------|
| Market Focus | US/International | China A-share focused |
| Agent Architecture | 6 simple agents | 4+ specialized agents |
| Debate Mechanism | Basic | Enhanced with consensus |
| Primary Market | None | Planned (v2) |
| Linkage Analysis | None | Differentiator (v3) |
| Engineering | Script-based | Production-grade |

---

## 10. Sources

- [TradingAgents: Multi-Agent Framework for Financial Trading](https://github.com/SysCV/TradingAgents) - Multi-agent debate patterns
- [Wind Financial Terminal Features](https://www.wind.com.cn/) - Institutional data coverage standards
- [Tushare Pro API Documentation](https://tushare.pro/) - A-share data availability
- [Akshare Documentation](https://akshare.akfamily.xyz/) - Alternative China financial data
- Product design document: 一二级市场一体化投研Agent 完整产品设计方案 (internal)

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Table Stakes | HIGH | Well-established from industry standards |
| Differentiators | MEDIUM | Based on product design doc + TradingAgents analysis |
| Anti-Features | HIGH | Clear from compliance requirements |
| Dependencies | MEDIUM | Logical deduction from architecture |

**Gaps to Address:**
- Specific user interviews would validate feature prioritization
- Compliance review needed for China securities regulations
- Performance benchmarks needed for Token optimization claims
