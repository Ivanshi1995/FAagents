# Testing Patterns

**Analysis Date:** 2026-04-23

## Test Framework Status

**Current State: NO TESTS IMPLEMENTED**

The codebase currently has **zero test coverage**. No test files, test directories, or testing configuration exists in the project.

**Missing Infrastructure:**
- No `tests/` directory
- No `pytest.ini`, `pyproject.toml`, or `setup.cfg` with test configuration
- No `conftest.py` for fixtures
- No test dependencies in `requirements.txt`

## Recommended Testing Setup

**Suggested Test Framework:**
- **pytest** - Primary test runner (industry standard for Python)
- **pytest-asyncio** - For testing async FastAPI endpoints
- **httpx** - Already in requirements, use `TestClient` for API testing

**Suggested Additions to `requirements.txt`:**
```
# Testing
pytest>=8.0.0
pytest-asyncio>=0.23.0
pytest-cov>=4.1.0
factory-boy>=3.3.0
```

## Recommended Test Organization

**Proposed Directory Structure:**
```
/Users/mac/FAagents/fa-agents/backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Shared fixtures
│   ├── unit/                    # Unit tests
│   │   ├── __init__.py
│   │   ├── test_text_processor.py
│   │   ├── test_token_tracker.py
│   │   ├── test_agents/
│   │   │   ├── __init__.py
│   │   │   ├── test_base_agent.py
│   │   │   ├── test_fundamental_agent.py
│   │   │   ├── test_sentiment_agent.py
│   │   │   └── test_strategist_agent.py
│   │   └── test_data/
│   │       ├── __init__.py
│   │       ├── test_cache.py
│   │       └── test_data_manager.py
│   ├── integration/             # Integration tests
│   │   ├── __init__.py
│   │   ├── test_api/
│   │   │   ├── __init__.py
│   │   │   ├── test_research.py
│   │   │   ├── test_tasks.py
│   │   │   └── test_reports.py
│   │   └── test_graph/
│   │       ├── __init__.py
│   │       └── test_workflow.py
│   └── e2e/                     # End-to-end tests
│       ├── __init__.py
│       └── test_full_research.py
```

## Critical Areas Requiring Tests

**1. Agent Logic (`/Users/mac/FAagents/fa-agents/backend/agents/`):**
- `BaseAgent._call_llm()` - LLM interaction with subprocess
- `FundamentalAgent.run()` - Financial data processing
- `SentimentAgent.run()` - News data cleaning and analysis
- `StrategistAgent._generate_views()` - View parsing logic
- `RouterAgent.run()` - Stock name resolution

**2. Data Layer (`/Users/mac/FAagents/fa-agents/backend/data/`):**
- `AkshareClient._safe_call()` - Exception handling
- `CacheManager.get()` / `set()` - Redis operations
- `DataManager` methods - Data aggregation

**3. API Endpoints (`/Users/mac/FAagents/fa-agents/backend/api/`):**
- `POST /research/stock` - Full research workflow
- `GET /research/result/{task_id}` - Result retrieval
- `GET /tasks` and `GET /tasks/{task_id}` - Task management
- `GET /reports` and `GET /reports/{report_id}` - Report access

**4. Utilities (`/Users/mac/FAagents/fa-agents/backend/utils/`):**
- `TextProcessor.clean_text()` - Regex patterns
- `TextProcessor.compress_financial_data()` - Data transformation
- `TokenTracker.count_tokens()` - Token estimation

**5. Graph Workflow (`/Users/mac/FAagents/fa-agents/backend/graph/`):**
- `build_research_graph()` - Workflow compilation
- Node transitions and state propagation

## Recommended Test Patterns

**Unit Test Pattern for Agents:**
```python
# tests/unit/test_agents/test_fundamental_agent.py
import pytest
from unittest.mock import Mock, patch
from agents.fundamental import FundamentalAgent

@pytest.fixture
def mock_tracker():
    tracker = Mock()
    tracker.check_budget.return_value = True
    return tracker

@pytest.fixture
def agent(mock_tracker):
    return FundamentalAgent(tracker=mock_tracker)

class TestFundamentalAgent:
    def test_run_with_missing_data(self, agent):
        """Should return error message when financial data unavailable"""
        state = {"stock_code": "000001.SZ", "stock_name": "Test"}
        
        with patch('agents.fundamental.data_manager') as mock_dm:
            mock_dm.get_financial_data.return_value = None
            result = agent.run(state)
        
        assert result["fundamental_analysis"] == "[财务数据获取失败]"
        assert result["status"] == "running"

    def test_run_with_valid_data(self, agent):
        """Should process financial data and return analysis"""
        state = {"stock_code": "000001.SZ", "stock_name": "Test"}
        mock_data = {"revenue": 100.5, "net_profit": 20.3, "roe": 0.15}
        
        with patch('agents.fundamental.data_manager') as mock_dm:
            mock_dm.get_financial_data.return_value = mock_data
            with patch.object(agent, '_call_llm', return_value="Analysis result"):
                result = agent.run(state)
        
        assert "fundamental_analysis" in result
        assert result["status"] == "running"
```

**API Integration Test Pattern:**
```python
# tests/integration/test_api/test_research.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

class TestResearchAPI:
    def test_create_research_missing_stock_code(self):
        """Should reject request without stock_code"""
        response = client.post("/research/stock", json={})
        assert response.status_code == 422

    def test_get_result_not_found(self):
        """Should return 404 for non-existent task"""
        response = client.get("/research/result/nonexistent")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_full_research_workflow(self, mock_graph):
        """Should complete full research workflow"""
        # Mock the graph execution
        pass
```

**Fixture Pattern for Database:**
```python
# tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.schemas import Base

@pytest.fixture(scope="session")
def engine():
    return create_engine("postgresql://test:test@localhost/test_fa_agents")

@pytest.fixture(scope="function")
def db_session(engine):
    connection = engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()
```

## Mocking Strategy

**External Services to Mock:**
1. **Ollama API** - Use `subprocess.run` mock to avoid actual LLM calls
2. **Akshare/Tushare APIs** - Mock financial data responses
3. **Redis** - Use `fakeredis` or mock `CacheManager`
4. **PostgreSQL** - Use test database or SQLite in-memory

**Mock Example for LLM:**
```python
@pytest.fixture
def mock_llm_response():
    return '{"response": "Test analysis result"}'

def test_call_llm_success(agent, mock_llm_response):
    with patch('subprocess.run') as mock_run:
        mock_run.return_value = Mock(
            returncode=0,
            stdout=mock_llm_response
        )
        result = agent._call_llm("system", "user", 100)
        assert result == "Test analysis result"
```

## Coverage Priorities

**High Priority (Core Business Logic):**
1. `/Users/mac/FAagents/fa-agents/backend/agents/strategist.py` - View parsing logic (fragile)
2. `/Users/mac/FAagents/fa-agents/backend/agents/base.py` - LLM interaction
3. `/Users/mac/FAagents/fa-agents/backend/api/research.py` - Main workflow

**Medium Priority (Data Layer):**
1. `/Users/mac/FAagents/fa-agents/backend/data/akshare_client.py` - Data fetching
2. `/Users/mac/FAagents/fa-agents/backend/utils/text_processor.py` - Text processing
3. `/Users/mac/FAagents/fa-agents/backend/utils/token_tracker.py` - Token counting

**Lower Priority (Simple CRUD/Schemas):**
1. `/Users/mac/FAagents/fa-agents/backend/models/crud.py` - Database operations
2. `/Users/mac/FAagents/fa-agents/backend/models/schemas.py` - Model definitions

## Testing Commands

**Recommended `pytest` configuration (add to `pyproject.toml`):**
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "-v --tb=short --cov=backend --cov-report=term-missing"
asyncio_mode = "auto"
```

**Run Commands:**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov-report=html

# Run specific test file
pytest tests/unit/test_agents/test_fundamental_agent.py

# Run with debugging
pytest -v --pdb

# Run only unit tests
pytest tests/unit/

# Run only integration tests
pytest tests/integration/
```

## Known Testing Challenges

**1. Subprocess-based LLM Calls:**
- `BaseAgent._call_llm()` uses `subprocess.run()` with curl
- Requires mocking subprocess or refactoring to use HTTP client

**2. External Data Dependencies:**
- Akshare/Tushare require network access
- Tests should mock all external API calls

**3. LangGraph Workflow:**
- Graph execution is complex to test
- Consider testing individual nodes separately

**4. Stateful Operations:**
- Database and Redis operations need cleanup
- Use transaction rollback pattern

---

*Testing analysis: 2026-04-23*

**Status:** No tests exist. High priority to add test coverage for agent logic and API endpoints.
