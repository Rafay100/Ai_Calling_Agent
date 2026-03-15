"""
Call Routes

Provides endpoints for call management and summaries.

Endpoints:
- GET /call-summary: Get call summary by ID
- POST /call-summary: Generate summary for a call
- GET /call/{call_sid}: Get call by Twilio SID
- DELETE /call/{call_id}: Delete a call record
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import structlog

from database.config import get_db
from database.models import Call, CallLog, ConversationMessage, CallStatus
from agents.calling_agent import get_agent

# Initialize router and logger
router = APIRouter(prefix="/call", tags=["Calls"])
logger = structlog.get_logger()


@router.get("/summary")
async def get_call_summary(
    call_id: Optional[int] = Query(default=None, description="Call ID"),
    call_sid: Optional[str] = Query(default=None, description="Twilio Call SID"),
    db: Session = Depends(get_db)
):
    """
    Get AI-generated summary for a specific call.
    
    Query Parameters:
    - call_id: Database call ID
    - call_sid: Twilio Call SID (alternative lookup)
    
    Returns:
    - Call summary
    - Sentiment analysis
    - Full transcript
    """
    logger.info("Fetching call summary", call_id=call_id, call_sid=call_sid)
    
    # Find the call
    call = None
    if call_id:
        call = db.query(Call).filter(Call.id == call_id).first()
    elif call_sid:
        call = db.query(Call).filter(Call.call_sid == call_sid).first()
    
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    # Get conversation messages
    messages = db.query(ConversationMessage).filter(
        ConversationMessage.call_id == call.id
    ).order_by(ConversationMessage.sequence).all()
    
    # Build transcript
    transcript = "\n".join([
        f"{'Caller' if msg.role == 'user' else 'Assistant'}: {msg.content}"
        for msg in messages
    ])
    
    return {
        "call_id": call.id,
        "call_sid": call.call_sid,
        "caller": call.from_number,
        "summary": call.summary or "Summary not yet generated",
        "sentiment": {
            "label": call.sentiment or "unknown",
            "score": call.sentiment_score or 0.5,
        },
        "duration_seconds": call.duration_seconds,
        "start_time": call.start_time.isoformat() if call.start_time else None,
        "transcript": transcript,
        "message_count": len(messages),
    }


@router.post("/summary/regenerate")
async def regenerate_call_summary(
    call_id: int,
    db: Session = Depends(get_db)
):
    """
    Regenerate AI summary for a call.
    
    Useful if the summary was not generated or needs to be updated.
    """
    logger.info("Regenerating call summary", call_id=call_id)
    
    call = db.query(Call).filter(Call.id == call_id).first()
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    # Get conversation messages
    messages = db.query(ConversationMessage).filter(
        ConversationMessage.call_id == call_id
    ).order_by(ConversationMessage.sequence).all()
    
    if not messages:
        raise HTTPException(status_code=400, detail="No conversation messages found")
    
    # Build transcript
    transcript = "\n".join([
        f"{'Caller' if msg.role == 'user' else 'Assistant'}: {msg.content}"
        for msg in messages
    ])
    
    # Generate new summary using AI agent
    agent = get_agent()
    summary = await agent.gpt_service.summarize_call(
        conversation=transcript,
        caller_number=call.from_number
    )
    
    # Analyze sentiment
    sentiment_result = await agent.gpt_service.analyze_sentiment(transcript)
    
    # Update call record
    call.summary = summary
    call.sentiment = sentiment_result.get("sentiment", "unknown")
    call.sentiment_score = sentiment_result.get("score", 0.5)
    db.commit()
    
    logger.info("Summary regenerated", call_id=call_id)
    
    return {
        "call_id": call_id,
        "summary": summary,
        "sentiment": sentiment_result,
        "regenerated_at": datetime.now().isoformat(),
    }


@router.get("/{call_sid}")
async def get_call_by_sid(call_sid: str, db: Session = Depends(get_db)):
    """
    Get complete call information by Twilio Call SID.
    """
    logger.info("Fetching call by SID", call_sid=call_sid[:10])
    
    call = db.query(Call).filter(Call.call_sid == call_sid).first()
    
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    # Get messages
    messages = db.query(ConversationMessage).filter(
        ConversationMessage.call_id == call.id
    ).order_by(ConversationMessage.sequence).all()
    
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
        },
        "transcript": [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
            }
            for msg in messages
        ]
    }


@router.delete("/{call_id}")
async def delete_call(call_id: int, db: Session = Depends(get_db)):
    """
    Delete a call record and all associated data.
    
    This is a destructive operation and cannot be undone.
    """
    logger.info("Deleting call", call_id=call_id)
    
    call = db.query(Call).filter(Call.id == call_id).first()
    
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    
    # Delete associated records (cascade should handle this)
    db.query(CallLog).filter(CallLog.call_id == call_id).delete()
    db.query(ConversationMessage).filter(ConversationMessage.call_id == call_id).delete()
    db.delete(call)
    db.commit()
    
    return {
        "message": "Call deleted successfully",
        "call_id": call_id,
        "deleted_at": datetime.now().isoformat(),
    }


@router.get("")
async def list_calls(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    status: Optional[str] = None,
    from_number: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List calls with optional filters.
    """
    logger.info("Listing calls", limit=limit, offset=offset)
    
    query = db.query(Call)
    
    if status:
        query = query.filter(Call.status == status.lower())
    
    if from_number:
        query = query.filter(Call.from_number == from_number)
    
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
                "id": c.id,
                "call_sid": c.call_sid,
                "from_number": c.from_number,
                "status": c.status,
                "start_time": c.start_time.isoformat() if c.start_time else None,
                "duration_seconds": c.duration_seconds,
                "summary": c.summary[:100] + "..." if c.summary and len(c.summary) > 100 else c.summary,
            }
            for c in calls
        ]
    }
