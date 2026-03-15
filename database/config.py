"""
Database Configuration - Auto-detect PostgreSQL or SQLite

Automatically uses PostgreSQL if available, otherwise falls back to SQLite.
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import Generator

# PostgreSQL URL from environment
POSTGRES_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/ai_calling_agent"
)

# Try PostgreSQL first, fallback to SQLite
engine = None
DATABASE_URL = None

try:
    engine = create_engine(
        POSTGRES_URL,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        echo=False
    )
    # Test connection
    with engine.connect() as conn:
        conn.execute(text('SELECT 1'))
    DATABASE_URL = POSTGRES_URL
    print("[OK] Database: PostgreSQL")
except Exception as e:
    # Fallback to SQLite
    DATABASE_URL = "sqlite:///./ai_calling_agent.db"
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    print(f"[OK] Database: SQLite (PostgreSQL unavailable)")

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db() -> Generator:
    """Dependency for database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables"""
    from database.models import Call, CallLog, ConversationMessage
    Base.metadata.create_all(bind=engine)
