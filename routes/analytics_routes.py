"""
Analytics Routes

Provides call analytics and statistics endpoints.

Endpoints:
- GET /analytics: Overall analytics dashboard
- GET /analytics/calls: List of all calls
- GET /analytics/calls/{call_id}: Specific call details
- GET /analytics/summary: Summary statistics
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import structlog

from database.config import get_db
from database.models import Call, CallLog, ConversationMessage, CallStatus

# Initialize router and logger
router = APIRouter(prefix="/analytics", tags=["Analytics"])
logger = structlog.get_logger()


@router.get("")
async def get_analytics(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive analytics dashboard.
    
    Returns statistics for the specified number of days including:
    - Total calls
    - Average call duration
    - Call status distribution
    - Sentiment analysis
    - Peak hours
    """
    logger.info("Fetching analytics", days=days)
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Total calls
    total_calls = db.query(Call).filter(
        Call.start_time >= start_date
    ).count()
    
    # Completed calls
    completed_calls = db.query(Call).filter(
        Call.start_time >= start_date,
        Call.status == CallStatus.COMPLETED.value
    ).count()
    
    # Average call duration (only for completed calls with duration)
    avg_duration_result = db.query(func.avg(Call.duration_seconds)).filter(
        Call.start_time >= start_date,
        Call.duration_seconds.isnot(None)
    ).first()
    avg_duration = float(avg_duration_result[0]) if avg_duration_result[0] else 0
    
    # Call status distribution
    status_distribution = db.query(
        Call.status,
        func.count(Call.id)
    ).filter(
        Call.start_time >= start_date
    ).group_by(Call.status).all()
    
    status_counts = {status: count for status, count in status_distribution}
    
    # Sentiment distribution
    sentiment_distribution = db.query(
        Call.sentiment,
        func.count(Call.id)
    ).filter(
        Call.start_time >= start_date,
        Call.sentiment.isnot(None)
    ).group_by(Call.sentiment).all()
    
    sentiment_counts = {sentiment: count for sentiment, count in sentiment_distribution}
    
    # Average sentiment score
    avg_sentiment_result = db.query(func.avg(Call.sentiment_score)).filter(
        Call.start_time >= start_date,
        Call.sentiment_score.isnot(None)
    ).first()
    avg_sentiment = float(avg_sentiment_result[0]) if avg_sentiment_result[0] else 0.5
    
    # Calls per day (last 7 days) - SQLite compatible
    daily_calls = db.query(
        func.date(Call.start_time).label('date'),
        func.count(Call.id)
    ).filter(
        Call.start_time >= end_date - timedelta(days=7)
    ).group_by(
        func.date(Call.start_time)
    ).order_by(
        func.date(Call.start_time)
    ).all()

    daily_breakdown = [
        {"date": str(date), "calls": count}
        for date, count in daily_calls
    ]
    
    # Busiest hours
    hourly_calls = db.query(
        extract('hour', Call.start_time).label('hour'),
        func.count(Call.id)
    ).filter(
        Call.start_time >= start_date
    ).group_by(
        extract('hour', Call.start_time)
    ).order_by(
        func.count(Call.id).desc()
    ).limit(5).all()
    
    peak_hours = [
        {"hour": int(hour), "calls": count}
        for hour, count in hourly_calls
    ]
    
    # Total conversation messages
    total_messages = db.query(ConversationMessage).join(Call).filter(
        Call.start_time >= start_date
    ).count()
    
    # Average messages per call
    avg_messages = total_messages / total_calls if total_calls > 0 else 0
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days,
        },
        "overview": {
            "total_calls": total_calls,
            "completed_calls": completed_calls,
            "completion_rate": round(completed_calls / total_calls * 100, 2) if total_calls > 0 else 0,
            "total_messages": total_messages,
        },
        "duration": {
            "average_seconds": round(avg_duration, 2),
            "average_minutes": round(avg_duration / 60, 2),
        },
        "sentiment": {
            "average_score": round(avg_sentiment, 3),
            "distribution": sentiment_counts,
        },
        "status_distribution": status_counts,
        "daily_breakdown": daily_breakdown,
        "peak_hours": peak_hours,
        "messages_per_call": round(avg_messages, 2),
    }


@router.get("/calls")
async def get_calls_list(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db)
):
    """
    Get list of all calls with pagination.
    
    Query Parameters:
    - limit: Number of results (1-500)
    - offset: Pagination offset
    - status: Filter by call status
    """
    logger.info("Fetching calls list", limit=limit, offset=offset, status=status)
    
    query = db.query(Call)
    
    if status:
        query = query.filter(Call.status == status.lower())
    
    total = query.count()
    calls = query.order_by(
        Call.start_time.desc()
    ).offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "calls": [
            {
                "id": call.id,
                "call_sid": call.call_sid,
                "from_number": call.from_number,
                "to_number": call.to_number,
                "status": call.status,
                "start_time": call.start_time.isoformat() if call.start_time else None,
                "end_time": call.end_time.isoformat() if call.end_time else None,
                "duration_seconds": call.duration_seconds,
                "summary": call.summary,
                "sentiment": call.sentiment,
                "sentiment_score": call.sentiment_score,
            }
            for call in calls
        ]
    }


@router.get("/calls/{call_id}")
async def get_call_details(call_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific call.
    
    Includes:
    - Call metadata
    - Full conversation transcript
    - All logs
    - Summary and sentiment
    """
    logger.info("Fetching call details", call_id=call_id)
    
    call = db.query(Call).filter(Call.id == call_id).first()
    
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    # Get conversation messages
    messages = db.query(ConversationMessage).filter(
        ConversationMessage.call_id == call_id
    ).order_by(ConversationMessage.sequence).all()
    
    # Get call logs
    logs = db.query(CallLog).filter(
        CallLog.call_id == call_id
    ).order_by(CallLog.timestamp).all()
    
    return {
        "call": {
            "id": call.id,
            "call_sid": call.call_sid,
            "from_number": call.from_number,
            "to_number": call.to_number,
            "status": call.status,
            "start_time": call.start_time.isoformat() if call.start_time else None,
            "end_time": call.end_time.isoformat() if call.end_time else None,
            "duration_seconds": call.duration_seconds,
            "summary": call.summary,
            "sentiment": call.sentiment,
            "sentiment_score": call.sentiment_score,
            "language": call.language,
            "call_metadata": call.call_metadata,
        },
        "transcript": [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "sequence": msg.sequence,
            }
            for msg in messages
        ],
        "logs": [
            {
                "id": log.id,
                "level": log.level,
                "event_type": log.event_type,
                "message": log.message,
                "timestamp": log.timestamp.isoformat(),
            }
            for log in logs
        ]
    }


@router.get("/summary")
async def get_summary(
    days: int = Query(default=7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """
    Get quick summary statistics for dashboard.
    """
    logger.info("Fetching summary", days=days)
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Quick stats
    total_calls = db.query(Call).filter(Call.start_time >= start_date).count()
    
    completed = db.query(Call).filter(
        Call.start_time >= start_date,
        Call.status == CallStatus.COMPLETED.value
    ).count()
    
    avg_duration_result = db.query(func.avg(Call.duration_seconds)).filter(
        Call.start_time >= start_date,
        Call.duration_seconds.isnot(None)
    ).first()
    
    avg_sentiment_result = db.query(func.avg(Call.sentiment_score)).filter(
        Call.start_time >= start_date,
        Call.sentiment_score.isnot(None)
    ).first()
    
    return {
        "period_days": days,
        "total_calls": total_calls,
        "completed_calls": completed,
        "average_duration_seconds": round(float(avg_duration_result[0]) if avg_duration_result[0] else 0, 2),
        "average_sentiment_score": round(float(avg_sentiment_result[0]) if avg_sentiment_result[0] else 0.5, 3),
        "generated_at": datetime.now().isoformat(),
    }


@router.get("/sentiment/trend")
async def get_sentiment_trend(
    days: int = Query(default=30, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """
    Get sentiment trend over time.
    """
    logger.info("Fetching sentiment trend", days=days)

    start_date = datetime.now() - timedelta(days=days)

    daily_sentiment = db.query(
        func.date(Call.start_time).label('date'),
        func.avg(Call.sentiment_score).label('avg_sentiment'),
        func.count(Call.id).label('call_count')
    ).filter(
        Call.start_time >= start_date,
        Call.sentiment_score.isnot(None)
    ).group_by(
        func.date(Call.start_time)
    ).order_by(
        func.date(Call.start_time)
    ).all()

    return {
        "period_days": days,
        "trend": [
            {
                "date": str(date),
                "average_sentiment": round(float(avg_sent), 3),
                "call_count": count,
            }
            for date, avg_sent, count in daily_sentiment
        ]
    }
