"""Tests for research API endpoints."""

from datetime import datetime
from unittest.mock import patch, MagicMock

import pytest


class TestCreateStockResearch:
    @patch("api.research.TaskCRUD.create_task")
    @patch("api.research.BackgroundTasks.add_task")
    def test_returns_pending_immediately(self, mock_add_task, mock_create_task, client):
        response = client.post("/research/stock", json={"stock_code": "000001.SZ"})

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "pending"
        assert "task_id" in data
        assert "message" in data
        mock_add_task.assert_called_once()
        mock_create_task.assert_called_once()

    def test_missing_stock_code(self, client):
        response = client.post("/research/stock", json={})
        assert response.status_code == 422


class TestGetResearchStatus:
    @patch("api.research.TaskCRUD.get_task")
    def test_returns_status(self, mock_get_task, client):
        mock_task = MagicMock()
        mock_task.status = "running"
        mock_task.stock_code = "000001.SZ"
        mock_task.stock_name = "平安银行"
        mock_task.created_at = datetime(2024, 1, 1, 12, 0, 0)
        mock_task.completed_at = None
        mock_task.duration_seconds = None
        mock_task.token_usage = 1000
        mock_task.error_message = None
        mock_get_task.return_value = mock_task

        response = client.get("/research/status/abc123")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"
        assert data["stock_code"] == "000001.SZ"

    @patch("api.research.TaskCRUD.get_task")
    def test_not_found(self, mock_get_task, client):
        mock_get_task.return_value = None

        response = client.get("/research/status/unknown")
        assert response.status_code == 404


class TestGetResearchResult:
    @patch("api.research.TaskCRUD.get_task")
    @patch("api.research.ReportCRUD.get_report_by_task")
    def test_returns_result(self, mock_get_report, mock_get_task, client):
        mock_task = MagicMock()
        mock_task.stock_code = "000001.SZ"
        mock_task.stock_name = "平安银行"
        mock_task.status = "completed"
        mock_task.token_usage = 1000
        mock_task.error_message = None
        mock_get_task.return_value = mock_task

        mock_report = MagicMock()
        mock_report.content = "# Report"
        mock_report.metadata_json = None
        mock_get_report.return_value = mock_report

        response = client.get("/research/result/abc123")

        assert response.status_code == 200
        data = response.json()
        assert data["task_id"] == "abc123"
        assert data["status"] == "completed"
        assert data["report"] == "# Report"

    @patch("api.research.TaskCRUD.get_task")
    def test_result_not_found(self, mock_get_task, client):
        mock_get_task.return_value = None

        response = client.get("/research/result/unknown")
        assert response.status_code == 404
