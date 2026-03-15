"""
Database Configuration - Auto-detect and use available database

This module provides a unified interface that works with both PostgreSQL and SQLite.
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import Generator

# Try PostgreSQL first
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/ai_calling_agent"
)

try:
    # Try PostgreSQL
    engine = create_engine(
        DATABASE_URL,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=os.getenv("ENVIRONMENT", "development") == "development"
    )
    # Test connection
    with engine.connect() as conn:
        conn.execute(text('SELECT 1'))
    print("✅ Using PostgreSQL database")
except Exception:
    # Fallback to SQLite
    DATABASE_URL = "sqlite:///./ai_calling_agent.db"
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    print("✅ Using SQLite database for local testing")

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class
Base = declarative_base()


def get_db() -> Generator:
    """Database session dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database tables"""
    from database.models import Call, CallLog, ConversationMessage
    Base.metadata.create_all(bind=engine)
