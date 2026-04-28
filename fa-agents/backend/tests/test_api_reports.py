"""Tests for reports API endpoints."""

from datetime import datetime
from unittest.mock import patch, MagicMock

import pytest


class TestListReports:
    @patch("api.reports.ReportCRUD.count_reports")
    @patch("api.reports.ReportCRUD.list_reports")
    def test_pagination_structure(self, mock_list, mock_count, client):
        mock_count.return_value = 42

        mock_report = MagicMock()
        mock_report.id = "r1"
        mock_report.task_id = "t1"
        mock_report.stock_code = "000001.SZ"
        mock_report.report_type = "stock_research"
        mock_report.content = "Short content"
        mock_report.risk_level = "中"
        mock_report.created_at = datetime(2024, 1, 1, 12, 0, 0)
        mock_list.return_value = [mock_report]

        response = client.get("/reports?limit=5&offset=10")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 42
        assert data["limit"] == 5
        assert data["offset"] == 10
        assert len(data["reports"]) == 1


class TestGetReport:
    @patch("api.reports.ReportCRUD.get_report")
    def test_returns_report(self, mock_get_report, client):
        mock_report = MagicMock()
        mock_report.id = "r1"
        mock_report.task_id = "t1"
        mock_report.stock_code = "000001.SZ"
        mock_report.report_type = "stock_research"
        mock_report.content = "# Report"
        mock_report.bull_view = "Bull"
        mock_report.bear_view = "Bear"
        mock_report.neutral_view = "Neutral"
        mock_report.final_conclusion = "Buy"
        mock_report.risk_level = "中"
        mock_report.created_at = datetime(2024, 1, 1, 12, 0, 0)
        mock_report.metadata_json = {"key": "value"}
        mock_get_report.return_value = mock_report

        response = client.get("/reports/r1")

        assert response.status_code == 200
        data = response.json()
        assert data["report_id"] == "r1"
        assert data["content"] == "# Report"

    @patch("api.reports.ReportCRUD.get_report")
    def test_not_found(self, mock_get_report, client):
        mock_get_report.return_value = None

        response = client.get("/reports/unknown")
        assert response.status_code == 404


class TestDownloadReport:
    @patch("api.reports.ReportCRUD.get_report")
    def test_download_markdown(self, mock_get_report, client):
        mock_report = MagicMock()
        mock_report.stock_code = "000001.SZ"
        mock_report.content = "# Report Content"
        mock_report.created_at = datetime(2024, 1, 15, 12, 0, 0)
        mock_get_report.return_value = mock_report

        response = client.get("/reports/r1/download")

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/markdown; charset=utf-8"
        assert 'attachment; filename="000001.SZ_20240115_report.md"' in response.headers["content-disposition"]
        assert response.text == "# Report Content"

    @patch("api.reports.ReportCRUD.get_report")
    def test_download_not_found(self, mock_get_report, client):
        mock_get_report.return_value = None

        response = client.get("/reports/unknown/download")
        assert response.status_code == 404
