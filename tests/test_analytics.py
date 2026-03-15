"""
Tests for Analytics Endpoints
"""

import pytest
from datetime import datetime, timedelta
from database.models import Call, CallStatus


class TestAnalyticsEndpoints:
    """Test analytics endpoints."""

    def test_get_analytics_empty(self, client):
        """Test analytics with no data."""
        response = client.get("/api/analytics")
        assert response.status_code == 200
        data = response.json()
        assert "period" in data
        assert "overview" in data
        assert data["overview"]["total_calls"] == 0

    def test_get_analytics_with_data(self, client, db_session, sample_call_data):
        """Test analytics with call data."""
        # Create a test call
        call = Call(**sample_call_data)
        db_session.add(call)
        db_session.commit()

        response = client.get("/api/analytics?days=30")
        assert response.status_code == 200
        data = response.json()
        assert data["overview"]["total_calls"] == 1
        assert data["overview"]["completed_calls"] == 1

    def test_get_analytics_summary(self, client):
        """Test analytics summary endpoint."""
        response = client.get("/api/analytics/summary")
        assert response.status_code == 200
        data = response.json()
        assert "period_days" in data
        assert "total_calls" in data
        assert "generated_at" in data

    def test_get_sentiment_trend(self, client):
        """Test sentiment trend endpoint."""
        response = client.get("/api/analytics/sentiment/trend")
        assert response.status_code == 200
        data = response.json()
        assert "period_days" in data
        assert "trend" in data
        assert isinstance(data["trend"], list)

    def test_get_calls_list(self, client):
        """Test calls list endpoint."""
        response = client.get("/api/analytics/calls")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "calls" in data
        assert "limit" in data
        assert "offset" in data

    def test_get_calls_list_with_status_filter(self, client, db_session, sample_call_data):
        """Test calls list with status filter."""
        call = Call(**sample_call_data)
        db_session.add(call)
        db_session.commit()

        response = client.get("/api/analytics/calls?status=completed")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    def test_get_call_details(self, client, db_session, sample_call_data):
        """Test getting call details by ID."""
        call = Call(**sample_call_data)
        db_session.add(call)
        db_session.commit()

        response = client.get(f"/api/analytics/calls/{call.id}")
        assert response.status_code == 200
        data = response.json()
        assert "call" in data
        assert "transcript" in data
        assert "logs" in data

    def test_get_call_details_not_found(self, client):
        """Test getting non-existent call."""
        response = client.get("/api/analytics/calls/99999")
        assert response.status_code == 404
