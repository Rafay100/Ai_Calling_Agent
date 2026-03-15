"""
Pytest Configuration and Fixtures

This module provides shared fixtures for all tests.
"""

import os
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Test database URL (SQLite in-memory for fast tests)
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def test_engine():
    """Create a test database engine."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    return engine


@pytest.fixture(scope="function")
def db_session(test_engine):
    """Create a fresh database session for each test."""
    from database.config import Base
    from database.models import Call, CallLog, ConversationMessage
    
    # Create all tables
    Base.metadata.create_all(bind=test_engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    from app.main import app
    
    # Override database dependency
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    from database.config import get_db
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Clean up overrides
    app.dependency_overrides.clear()


@pytest.fixture
def sample_call_data():
    """Sample call data for testing."""
    return {
        "call_sid": "CA123456789",
        "from_number": "+1234567890",
        "to_number": "+1987654321",
        "status": "completed",
        "duration_seconds": 120.5,
        "summary": "Test call summary",
        "sentiment": "positive",
        "sentiment_score": 0.85,
        "language": "en",
    }


@pytest.fixture
def sample_message_data():
    """Sample conversation message data."""
    return {
        "role": "user",
        "content": "Hello, I need help with my account",
        "sequence": 1,
    }


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Mock environment variables for testing."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-elevenlabs-key")
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "AC-test-sid")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("TWILIO_PHONE_NUMBER", "+1234567890")
    monkeypatch.setenv("DATABASE_URL", TEST_DATABASE_URL)
    monkeypatch.setenv("ENVIRONMENT", "testing")
