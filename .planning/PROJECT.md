# FA Agents - 一二级市场一体化投研Agent

## What This Is

基于多智能体协同的投研分析平台，覆盖二级市场个股投研、基本面分析、舆情分析、多立场辩论决策。

**当前阶段**：v1 已完成（4/4 Phases），进入 v2 开发
**v1目标**：实现"输入股票代码 → 输出投研报告"的完整闭环 ✅
**v2目标**：一级市场投研覆盖（IPO/定增）+ 专业PDF报告（可视化图表）
**长期愿景**：从个人/团队内部工具逐步演进为商业化SaaS产品

## Core Value

让单个股票的投研分析从数据收集到结论输出**全自动化**，10分钟内生成专业级分析报告，辅助投资决策。

## Context

### 当前状态
- **v1 已完成**：4个核心Agent、LangGraph流程编排、数据层、API层、Streamlit前端
- **Phase 1已完成**：LLM可切换、结构化输出校验、LLM重试、异常处理与配置体系
- **Phase 2已完成**：数据缓存与新鲜度、数据重试与熔断、质量评分与回退机制
- **Phase 3已完成**：异步任务、报告下载、分页增强、测试套件（pytest 25 passed）
- **Phase 4已完成**：Streamlit前端（股票输入、状态轮询、报告查看/下载）
- **技术栈**：FastAPI + LangGraph + Ollama（本地LLM）+ Akshare/Tushare + PostgreSQL + Redis
- **输出格式**：Markdown报告（v2升级为PDF）

### v1目标（当前里程碑）
实现投研流程完全闭环：
1. 输入股票代码
2. 自动收集数据（财务、新闻、市场情绪）
3. 多Agent协同分析（基本面+舆情+多立场辩论）
4. 生成结构化Markdown报告
5. 报告可下载/查看

### v2 目标（当前里程碑）
- 一级市场投研覆盖：IPO分析Agent、定增分析Agent、一二级估值联动
- PDF报告生成：可视化图表（K线、雷达图、估值对比）、专业PDF排版（中文支持、页眉页脚）
- 报告模板系统：个股/IPO/定增三类报告模板
- 前端增强：投研类型选择、PDF下载

### v3 及以后（后续里程碑）
- 飞书推送集成
- 批量日报（自选池定时分析）
- 知识库RAG（历史报告检索）
- 商业化SaaS化改造
- 用户认证与权限

## Requirements

### Validated
- ✓ 多Agent协同架构（LangGraph编排）
- ✓ 基础数据源接入（Akshare/Tushare）
- ✓ 基本面分析Agent
- ✓ 舆情分析Agent
- ✓ 投研推演Agent（三方观点+结论）
- ✓ Markdown报告生成

### Validated (v2)
- [x] 一级市场数据层（IPO申报、定增预案）
- [x] IPO分析Agent
- [x] 定增分析Agent
- [ ] 一二级估值联动分析（已递延至 v3）
- [x] 报告可视化图表（K线、雷达图、估值对比）
- [x] PDF报告生成引擎
- [x] 报告模板系统（个股/IPO/定增）
- [x] 前端投研类型选择与PDF下载

### Validated (v1)
- [x] 数据库持久化（任务、报告存储）
- [x] LLM可配置化（本地Ollama + 云端API切换）
- [x] 报告查询/下载API
- [x] 基础Web界面（股票输入+报告查看）
- [x] 数据缓存优化（Redis）
- [x] 错误处理与重试机制

### Out of Scope
- 飞书推送集成 — v3实现，先完成核心投研能力
- 批量日报 — v3实现，先支持单任务分析
- 知识库RAG — v3实现，先积累报告数据
- 用户认证/权限 — v3商业化阶段再考虑
- SaaS多租户 — v3商业化阶段再考虑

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
*Last updated: 2026-04-26*
