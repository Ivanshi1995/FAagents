# FA Agents - 一二级市场一体化投研Agent

## What This Is

基于多智能体协同的投研分析平台，覆盖二级市场个股投研、基本面分析、舆情分析、多立场辩论决策。

**当前阶段**：MVP已完成，进入v1迭代阶段
**v1目标**：实现"输入股票代码 → 输出投研报告"的完整闭环
**长期愿景**：从个人/团队内部工具逐步演进为商业化SaaS产品

## Core Value

让单个股票的投研分析从数据收集到结论输出**全自动化**，10分钟内生成专业级分析报告，辅助投资决策。

## Context

### 当前状态
- **MVP已完成**：4个核心Agent（Router、Fundamental、Sentiment、Strategist）、LangGraph流程编排、基础数据源封装
- **技术栈**：FastAPI + LangGraph + Ollama（本地LLM）+ Akshare/Tushare
- **输出格式**：Markdown报告

### v1目标（当前里程碑）
实现投研流程完全闭环：
1. 输入股票代码
2. 自动收集数据（财务、新闻、市场情绪）
3. 多Agent协同分析（基本面+舆情+多立场辩论）
4. 生成结构化Markdown报告
5. 报告可下载/查看

### v2及以后（后续里程碑）
- PDF报告生成（专业排版+可视化图表）
- 一级市场Agent（IPO、定增分析）
- 一二级联动分析
- 飞书推送集成
- 批量日报（自选池定时分析）
- 商业化SaaS化改造

## Requirements

### Validated
- ✓ 多Agent协同架构（LangGraph编排）
- ✓ 基础数据源接入（Akshare/Tushare）
- ✓ 基本面分析Agent
- ✓ 舆情分析Agent
- ✓ 投研推演Agent（三方观点+结论）
- ✓ Markdown报告生成

### Active
- [ ] 数据库持久化（任务、报告存储）
- [ ] LLM可配置化（本地Ollama + 云端API切换）
- [ ] 报告查询/下载API
- [ ] 基础Web界面（股票输入+报告查看）
- [ ] 数据缓存优化（Redis）
- [ ] 错误处理与重试机制

### Out of Scope
- PDF报告生成 — v2实现，需要专业排版和可视化
- 一级市场Agent — v2实现，当前聚焦二级市场
- 一二级联动分析 — v2实现，依赖一级市场Agent
- 飞书推送集成 — v2实现，先保证核心流程闭环
- 批量日报 — v2实现，先支持单股分析
- 用户认证/权限 — v2商业化阶段再考虑

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| 先Markdown后PDF | 快速验证报告质量，PDF排版复杂度高 | v1输出Markdown，v2再升级 |
| 先单股后批量 | 单股流程跑通是批量基础 | v1专注单股分析体验 |
| LLM本地+云端可配置 | 当前Ollama成本低，但质量不稳定；云端LLM可提升分析质量 | 架构支持切换，逐步迁移 |
| 个人开发者优先 | 团队规模小，追求快速迭代 | 功能优先，工程化适度 |

## Constraints

- **人力**：单人开发，追求高ROI功能
- **时间**：无硬性deadline，但追求快速交付可用版本
- **成本**：当前使用免费/低成本方案（Ollama本地模型、Akshare免费数据）
- **质量**：投研报告需达到"可用"标准（逻辑自洽、数据准确），不要求"专业分析师"水平

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-23 after initialization*
