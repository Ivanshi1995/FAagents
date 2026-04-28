# Phase 3 Plan 02 Summary: Report Download & Pagination

**Completed**: 2026-04-24
**Duration**: ~8 min
**Type**: Execute
**Requirements**: API-06, API-07

## What Was Done

Added report download endpoint and fixed pagination to return true total counts.

### Changes

#### 1. `api/reports.py` — Download endpoint

Added `GET /reports/{report_id}/download`:
- Returns `PlainTextResponse` with `text/markdown; charset=utf-8` content type
- Sets `Content-Disposition: attachment; filename="{stock_code}_{date}_report.md"`
- Returns 404 if report not found

#### 2. `api/reports.py` and `api/tasks.py` — Fixed pagination

**Before**: `total` field returned the count of items on the current page (e.g., `limit=5` → `total=5` even if DB has 100 records).

**After**: `total` returns the actual database count via `count_tasks()` / `count_reports()`. Response now includes `limit` and `offset` fields for client-side pagination logic.

#### 3. `models/crud.py` — Count methods

Added `TaskCRUD.count_tasks()` and `ReportCRUD.count_reports()` using SQLAlchemy `.count()`.

### Verification

| Check | Status |
|-------|--------|
| GET /reports/{id}/download returns markdown file | ✅ (tested) |
| Download filename contains stock_code + date | ✅ (tested) |
| GET /tasks returns true total count | ✅ (tested) |
| GET /reports pagination returns true total | ✅ (tested) |
| FastAPI app loads | ✅ |

## Files Modified

- `api/reports.py`
- `api/tasks.py`
- `models/crud.py`
