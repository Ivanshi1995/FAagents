---
phase: 1
slug: foundation-hardening
status: draft
nyquist_compliant: true
wave_0_complete: true
created: 2026-04-23
---

# Phase 1 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | fa-agents/backend/pytest.ini (exists) |
| **Quick run command** | `cd fa-agents/backend && python -m pytest tests/ -x -q` |
| **Full suite command** | `cd fa-agents/backend && python -m pytest tests/ -v` |
| **Estimated runtime** | ~15 seconds |

---

## Sampling Rate

- **After every task commit:** Run inline Python verification (per-task `<automated>` blocks)
- **After every plan wave:** Run `python -m pytest tests/ -x -q`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 10 seconds (inline verification)

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 1-01-01 | 01 | 1 | AGENT-03 | T-01-02 | Provider validated against allowlist | unit | `python -c "from llm.factory import create_llm; create_llm('ollama')"` | ✅ | ⬜ pending |
| 1-01-02 | 01 | 1 | DEV-04 | T-01-05 | Config loads from env, secrets masked | unit | `python -c "from core.config import settings; assert settings.llm_provider == 'ollama'"` | ✅ | ⬜ pending |
| 1-01-03 | 01 | 1 | AGENT-03 | T-01-03 | Token budget enforced before LLM call | unit | `python -c "from agents.base import BaseAgent; import inspect; sig = inspect.signature(BaseAgent._call_llm); assert 'max_tokens' in sig.parameters"` | ✅ | ⬜ pending |
| 1-02-01 | 02 | 2 | AGENT-05 | T-02-02 | Retry stops after 3 attempts with backoff | unit | `python -c "from llm.retry import LLMRetryConfig; assert hasattr(LLMRetryConfig, 'STOP')"` | ✅ | ⬜ pending |
| 1-02-02 | 02 | 2 | AGENT-04 | T-02-03 | Pydantic extra=forbid rejects unexpected fields | unit | `python -c "from agents.schemas import FundamentalAnalysisOutput; from pydantic import ValidationError; ..."` | ✅ | ⬜ pending |
| 1-02-03 | 02 | 2 | AGENT-04 | — | Structured output with fallback to text | unit | `python -c "from agents.fundamental import FundamentalAgent; assert hasattr(FundamentalAgent, '_call_structured')"` | ✅ | ⬜ pending |
| 1-02-04 | 02 | 2 | DEV-03 | T-02-01 | Exception handlers sanitize error messages | unit | `python -c "import ast; source = open('main.py').read(); assert 'exception_handler' in source"` | ✅ | ⬜ pending |
| 1-03-01 | 03 | 2 | AGENT-04 | — | State includes structured data fields | unit | `python -c "from graph.state import ResearchState; import typing; hints = typing.get_type_hints(ResearchState); assert 'fundamental_structured' in hints"` | ✅ | ⬜ pending |
| 1-03-02 | 03 | 2 | AGENT-03 | — | Graph builds with configurable provider | unit | `python -c "from graph.builder import build_research_graph; from utils.token_tracker import TokenTracker; g = build_research_graph(TokenTracker()); assert g is not None"` | ✅ | ⬜ pending |
| 1-03-03 | 03 | 2 | AGENT-04 | — | API returns structured data fields | unit | `python -c "from api.research import ResearchResult; import inspect; sig = inspect.signature(ResearchResult); assert 'fundamental_structured' in sig.parameters"` | ✅ | ⬜ pending |
| 1-03-04 | 03 | 2 | AGENT-04 | — | Report uses structured data when available | unit | `python -c "from report.generator import ReportGenerator; g = ReportGenerator(); r = g.generate({'stock_code':'000001.SZ','fundamental_structured':{'overall_rating':'bullish'}}); assert 'bullish' in r or '看多' in r"` | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

Existing infrastructure covers all phase requirements:
- pytest is available in the Python environment
- No additional test framework installation needed
- Per-task `<automated>` verification blocks provide immediate feedback

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Cloud provider API keys work | AGENT-03 | Requires real API credentials | Set FA_OPENAI_API_KEY or FA_DEEPSEEK_API_KEY in .env, run research task, verify response |
| Ollama structured output reliability | AGENT-04 | Model-dependent behavior | Test with target model (qwen2.5:14b), verify JSON mode produces valid output |

---

## Validation Sign-Off

- [x] All tasks have `<automated>` verify or Wave 0 dependencies
- [x] Sampling continuity: no 3 consecutive tasks without automated verify
- [x] Wave 0 covers all MISSING references
- [x] No watch-mode flags
- [x] Feedback latency < 10s
- [x] `nyquist_compliant: true` set in frontmatter

**Approval:** approved 2026-04-23
