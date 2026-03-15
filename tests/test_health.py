"""
Tests for Health Endpoints
"""

import pytest
from fastapi.testclient import TestClient


class TestHealthEndpoints:
    """Test health check endpoints."""

    def test_root_endpoint(self, client):
        """Test the root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "AI Calling Agent"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
        assert data["documentation"] == "/docs"

    def test_health_endpoint(self, client):
        """Test the health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ai-calling-agent"

    def test_readiness_endpoint(self, client):
        """Test the readiness check endpoint."""
        response = client.get("/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["ready", "not_ready"]
        assert "checks" in data
        assert "database" in data["checks"]
        assert "openai" in data["checks"]
        assert "elevenlabs" in data["checks"]
        assert "twilio" in data["checks"]
