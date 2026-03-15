"""
Database Models

This module defines all SQLAlchemy ORM models for the AI Calling Agent application.
Models represent:
- Call: Information about each phone call
- CallLog: Detailed logs of call events
- ConversationMessage: Messages exchanged during a call
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database.config import Base
from datetime import datetime
from enum import Enum as PyEnum
import json


class CallStatus(str, PyEnum):
    """Enumeration of possible call statuses"""
    INITIATED = "initiated"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BUSY = "busy"
    NO_ANSWER = "no_answer"


class Call(Base):
    """
    Call Model
    
    Stores information about each phone call including:
    - Caller information
    - Call duration and status
    - AI-generated summary
    - Sentiment analysis results
    """
    __tablename__ = "calls"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Call identification from Twilio
    call_sid = Column(String(100), unique=True, index=True, nullable=False)
    
    # Caller information
    from_number = Column(String(20), nullable=False)
    to_number = Column(String(20), nullable=False)
    
    # Call status
    status = Column(String(20), default=CallStatus.INITIATED.value)
    
    # Timing information
    start_time = Column(DateTime, default=func.now())
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # AI-generated summary after call ends
    summary = Column(Text, nullable=True)
    
    # Sentiment analysis (positive, neutral, negative)
    sentiment = Column(String(20), nullable=True)
    sentiment_score = Column(Float, nullable=True)
    
    # Language detected/used
    language = Column(String(10), default="en")

    # Additional metadata (renamed from 'metadata' which is reserved)
    call_metadata = Column(JSON, default=dict)

    # Relationships
    logs = relationship("CallLog", back_populates="call", cascade="all, delete-orphan")
    messages = relationship("ConversationMessage", back_populates="call", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Call(id={self.id}, from={self.from_number}, status={self.status})>"


class CallLog(Base):
    """
    CallLog Model
    
    Stores detailed event logs for each call including:
    - API requests and responses
    - Errors and warnings
    - Processing timestamps
    """
    __tablename__ = "call_logs"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to Call
    call_id = Column(Integer, ForeignKey("calls.id"), nullable=False)
    
    # Log level (INFO, WARNING, ERROR, DEBUG)
    level = Column(String(10), default="INFO")
    
    # Event type (STT, LLM, TTS, TWILIO, etc.)
    event_type = Column(String(50), nullable=False)
    
    # Log message
    message = Column(Text, nullable=False)
    
    # Additional data in JSON format
    data = Column(JSON, default=dict)
    
    # Timestamp
    timestamp = Column(DateTime, default=func.now())
    
    # Relationship
    call = relationship("Call", back_populates="logs")
    
    def __repr__(self):
        return f"<CallLog(id={self.id}, call_id={self.call_id}, level={self.level})>"


class ConversationMessage(Base):
    """
    ConversationMessage Model
    
    Stores the conversation transcript between caller and AI agent.
    Each message includes:
    - Role (user or assistant)
    - Content (text)
    - Timestamp
    - Audio metadata if applicable
    """
    __tablename__ = "conversation_messages"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to Call
    call_id = Column(Integer, ForeignKey("calls.id"), nullable=False)
    
    # Message role: 'user' (caller) or 'assistant' (AI)
    role = Column(String(20), nullable=False)
    
    # Message content (transcribed text or AI response)
    content = Column(Text, nullable=False)
    
    # Sequence number for ordering messages
    sequence = Column(Integer, nullable=False)
    
    # Audio information
    audio_duration = Column(Float, nullable=True)  # Duration in seconds
    audio_sid = Column(String(100), nullable=True)  # Twilio recording SID
    
    # Timestamp
    timestamp = Column(DateTime, default=func.now())
    
    # Relationship
    call = relationship("Call", back_populates="messages")
    
    def __repr__(self):
        return f"<ConversationMessage(id={self.id}, role={self.role}, call_id={self.call_id})>"
