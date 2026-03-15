"""
Voice Routes

Handles Twilio Voice API webhooks for incoming calls.
This is the main entry point for phone calls to the AI agent.

Endpoints:
- POST /voice: Main webhook for call handling
- POST /voice/stream: Streaming audio endpoint
- POST /voice/status: Call status updates
"""

import base64
from fastapi import APIRouter, Request, Response, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from twilio.twiml.voice_response import VoiceResponse, Gather, Say, Play, Record
from twilio.twiml.messaging_response import MessagingResponse
from sqlalchemy.orm import Session
from typing import Optional
import structlog
import os

from database.config import get_db
from database.models import Call, CallLog, CallStatus, ConversationMessage
from agents.calling_agent import get_agent

# Initialize router and logger
router = APIRouter(prefix="/voice", tags=["Voice"])
logger = structlog.get_logger()


@router.post("")
async def handle_incoming_call(request: Request, db: Session = Depends(get_db)):
    """
    Handle incoming call from Twilio.
    
    This endpoint is called when someone calls your Twilio phone number.
    It returns TwiML instructions to answer the call and start listening.
    
    Twilio sends form data with call details:
    - From: Caller's phone number
    - To: Your Twilio number
    - CallSid: Unique call identifier
    - Direction: inbound/outbound
    """
    form_data = await request.form()
    
    call_sid = form_data.get("CallSid", "unknown")
    from_number = form_data.get("From", "unknown")
    to_number = form_data.get("To", "unknown")
    direction = form_data.get("Direction", "inbound")
    
    logger.info("Incoming call received",
               call_sid=call_sid[:10],
               from_number=from_number,
               direction=direction)
    
    # Create call record in database
    call = Call(
        call_sid=call_sid,
        from_number=from_number,
        to_number=to_number,
        status=CallStatus.IN_PROGRESS.value,
    )
    db.add(call)
    
    # Create initial log entry
    log = CallLog(
        call_id=call.id,
        level="INFO",
        event_type="TWILIO",
        message=f"Incoming call from {from_number}",
        data={"direction": direction},
    )
    db.add(log)
    db.commit()
    
    # Create TwiML response
    response = VoiceResponse()
    
    # Add greeting and start gathering speech
    # Using <Gather> with speech model for real-time transcription
    gather = Gather(
        input='speech',
        action=f'/voice/process?call_sid={call_sid}&caller={from_number}',
        method='POST',
        language='en-US',
        speech_model='phone_call',  # Optimized for phone audio
        speech_timeout='auto',
        partial_results=False,
        timeout=5,
    )
    
    # Greeting message
    gather.say(
        "Hello! Thank you for calling. I'm your AI assistant. How can I help you today?",
        voice='alice',
        language='en-US'
    )
    
    response.append(gather)
    
    # Fallback if no speech detected
    response.redirect('/voice/no-input')
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/process")
async def process_speech(request: Request, db: Session = Depends(get_db)):
    """
    Process speech input from Twilio Gather.
    
    This endpoint receives transcribed speech from Twilio and generates
    an AI response.
    """
    form_data = await request.form()
    
    call_sid = form_data.get("CallSid", "")
    caller = form_data.get("caller", "")
    speech_result = form_data.get("SpeechResult", "")
    
    logger.info("Processing speech result",
               call_sid=call_sid[:10] if call_sid else "unknown",
               speech_result=speech_result[:50] if speech_result else "")
    
    # Get the AI agent
    agent = get_agent()
    
    # Create response
    response = VoiceResponse()
    
    if not speech_result:
        # No speech detected
        response.say("I didn't catch that. Could you please repeat?", voice='alice')
        response.redirect(f'/voice/process?call_sid={call_sid}&caller={caller}')
        return Response(content=str(response), media_type="application/xml")
    
    try:
        # Get AI response (we'll use text-based for Gather, audio for streaming)
        # For Gather, we just need the text response
        conversation = agent._get_or_create_conversation(call_sid)
        
        # Add user message
        conversation.add_message("user", speech_result)
        
        # Generate AI response
        ai_response = await agent.gpt_service.chat(
            message=speech_result,
            conversation_history=conversation.get_history()
        )
        
        # Add assistant response
        conversation.add_message("assistant", ai_response)
        
        # Log the exchange
        call = db.query(Call).filter(Call.call_sid == call_sid).first()
        if call:
            # Log user message
            user_msg = ConversationMessage(
                call_id=call.id,
                role="user",
                content=speech_result,
                sequence=conversation.message_count,
            )
            db.add(user_msg)
            
            # Log assistant message
            assistant_msg = ConversationMessage(
                call_id=call.id,
                role="assistant",
                content=ai_response,
                sequence=conversation.message_count + 1,
            )
            db.add(assistant_msg)
            db.commit()
        
        # Add response to TwiML
        gather = Gather(
            input='speech',
            action=f'/voice/process?call_sid={call_sid}&caller={caller}',
            method='POST',
            language='en-US',
            speech_model='phone_call',
            timeout=5,
        )
        gather.say(ai_response, voice='alice', language='en-US')
        response.append(gather)
        
        return Response(content=str(response), media_type="application/xml")
        
    except Exception as e:
        logger.error("Error processing speech", error=str(e))
        response.say("I apologize, I'm having trouble understanding. Could you repeat that?")
        response.redirect(f'/voice/process?call_sid={call_sid}&caller={caller}')
        return Response(content=str(response), media_type="application/xml")


@router.post("/no-input")
async def handle_no_input(request: Request):
    """
    Handle case when no speech input is detected.
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid", "")
    
    response = VoiceResponse()
    response.say("I didn't hear anything. Please go ahead and speak.")
    response.redirect(f'/voice/process?call_sid={call_sid}')
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/status")
async def call_status_update(request: Request, db: Session = Depends(get_db)):
    """
    Receive call status updates from Twilio.
    
    Twilio sends status updates when call state changes:
    - initiated, ringing, in-progress, completed, busy, failed, no-answer
    """
    form_data = await request.form()
    
    call_sid = form_data.get("CallSid", "")
    call_status = form_data.get("CallStatus", "")
    duration = form_data.get("CallDuration", "0")
    
    logger.info("Call status update",
               call_sid=call_sid[:10] if call_sid else "unknown",
               status=call_status,
               duration=duration)
    
    # Update call record
    call = db.query(Call).filter(Call.call_sid == call_sid).first()
    if call:
        call.status = call_status.lower()
        
        if call_status in ["completed", "busy", "failed", "no-answer"]:
            from datetime import datetime
            call.end_time = datetime.now()
            try:
                call.duration_seconds = float(duration)
            except ValueError:
                pass
            
            # End the conversation and generate summary
            agent = get_agent()
            summary_data = await agent.end_call(
                call_sid=call_sid,
                caller_number=call.from_number
            )
            
            call.summary = summary_data.get("summary", "")
            call.sentiment = summary_data.get("sentiment", "unknown")
            call.sentiment_score = summary_data.get("sentiment_score", 0.5)
        
        db.commit()
        
        # Log status change
        log = CallLog(
            call_id=call.id,
            level="INFO",
            event_type="TWILIO_STATUS",
            message=f"Call status changed to {call_status}",
            data={"duration": duration},
        )
        db.add(log)
        db.commit()
    
    return Response(status_code=200)


@router.post("/stream")
async def handle_audio_stream(request: Request, db: Session = Depends(get_db)):
    """
    Handle real-time audio streaming from Twilio.
    
    This endpoint receives audio chunks via Twilio Media Streams
    for real-time processing.
    """
    # Get request data (Twilio sends WebSocket messages)
    # For now, we'll handle this as a fallback for non-streaming
    logger.info("Audio stream request received")
    
    response = VoiceResponse()
    response.say("Streaming mode is being configured.")
    
    return Response(content=str(response), media_type="application/xml")


@router.get("/test")
async def test_voice_endpoint():
    """
    Test endpoint to verify voice routes are working.
    """
    return {
        "status": "ok",
        "message": "Voice API is running",
        "endpoints": [
            "POST /voice - Handle incoming calls",
            "POST /voice/process - Process speech",
            "POST /voice/status - Call status updates",
            "POST /voice/stream - Audio streaming",
        ]
    }
