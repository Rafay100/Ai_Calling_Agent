"""
AI Calling Agent

This module implements the main AI calling agent that orchestrates:
- Speech-to-Text conversion
- LLM-based conversation
- Text-to-Speech generation
- Conversation memory management
- Call summarization
"""

import os
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import structlog
from dotenv import load_dotenv

from services.whisper_service import WhisperService
from services.gpt_service import GPTService
from services.elevenlabs_service import ElevenLabsService

# Load environment variables
load_dotenv()

# Initialize logger
logger = structlog.get_logger()


class ConversationManager:
    """
    Manages conversation history and context for a single call.
    
    Features:
    - Message history tracking
    - Context window management
    - Message formatting for LLM
    """
    
    def __init__(self, max_history: int = 10):
        """
        Initialize conversation manager.
        
        Args:
            max_history: Maximum number of messages to retain
        """
        self.max_history = max_history
        self.messages: List[Dict[str, str]] = []
        self.started_at = datetime.now()
        self.logger = logger.bind(component="conversation_manager")
    
    def add_message(self, role: str, content: str) -> None:
        """
        Add a message to the conversation history.
        
        Args:
            role: 'user' or 'assistant'
            content: Message content
        """
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # Trim history if exceeds max
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]
        
        self.logger.debug("Message added", role=role, content_preview=content[:50])
    
    def get_history(self) -> List[Dict[str, str]]:
        """
        Get conversation history formatted for LLM API.
        
        Returns:
            List of message dictionaries with role and content
        """
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.messages
        ]
    
    def get_full_transcript(self) -> str:
        """
        Get full conversation transcript as text.
        
        Returns:
            Formatted transcript string
        """
        lines = []
        for msg in self.messages:
            speaker = "Caller" if msg["role"] == "user" else "Assistant"
            lines.append(f"{speaker}: {msg['content']}")
        return "\n".join(lines)
    
    def clear(self) -> None:
        """Clear conversation history."""
        self.messages = []
        self.logger.info("Conversation history cleared")
    
    @property
    def message_count(self) -> int:
        """Get number of messages in history."""
        return len(self.messages)
    
    @property
    def duration(self) -> float:
        """Get conversation duration in seconds."""
        return (datetime.now() - self.started_at).total_seconds()


class CallingAgent:
    """
    Main AI Calling Agent that orchestrates the call flow.
    
    This agent handles:
    - Processing incoming audio
    - Transcribing speech to text
    - Generating AI responses
    - Converting responses to speech
    - Managing conversation context
    - Summarizing calls
    """
    
    def __init__(
        self,
        whisper_model: str = "whisper-1",
        gpt_model: str = None,
        elevenlabs_voice: str = None,
        system_prompt: str = None,
    ):
        """
        Initialize the calling agent with all required services.
        
        Args:
            whisper_model: Whisper model for STT
            gpt_model: GPT model for LLM
            elevenlabs_voice: Voice ID for TTS
            system_prompt: Custom system prompt
        """
        self.logger = logger.bind(agent="calling_agent")
        
        # Initialize services
        self.whisper_service = WhisperService(model=whisper_model)
        self.gpt_service = GPTService(
            model=gpt_model,
            system_prompt=system_prompt
        )
        self.elevenlabs_service = ElevenLabsService(voice_id=elevenlabs_voice)
        
        # Conversation managers indexed by call SID
        self.conversations: Dict[str, ConversationManager] = {}
        
        # Call metadata
        self.call_metadata: Dict[str, Dict] = {}
        
        self.logger.info("CallingAgent initialized")
    
    def _get_or_create_conversation(self, call_sid: str) -> ConversationManager:
        """
        Get existing conversation or create new one for a call.
        
        Args:
            call_sid: Twilio call SID
            
        Returns:
            ConversationManager for the call
        """
        if call_sid not in self.conversations:
            self.conversations[call_sid] = ConversationManager()
            self.logger.info("New conversation created", call_sid=call_sid[:10])
        
        return self.conversations[call_sid]
    
    async def process_audio(
        self, 
        audio_data: bytes, 
        call_sid: str,
        caller_number: str = None
    ) -> Tuple[str, bytes, Dict]:
        """
        Process incoming audio and generate response.
        
        This is the main method called for each audio segment from the caller.
        
        Args:
            audio_data: Raw audio bytes from caller
            call_sid: Twilio call SID
            caller_number: Caller's phone number
            
        Returns:
            Tuple of (transcribed_text, response_audio, metadata)
        """
        self.logger.info("Processing audio",
                        call_sid=call_sid[:10],
                        audio_size=len(audio_data))
        
        metadata = {
            "call_sid": call_sid,
            "caller_number": caller_number,
            "timestamp": datetime.now().isoformat(),
        }
        
        try:
            # Step 1: Transcribe audio to text
            transcribed_text, detected_language, confidence = await self.whisper_service.transcribe(
                audio_data=audio_data,
                language="en"  # Can be made dynamic based on detection
            )
            
            metadata["transcription"] = {
                "text": transcribed_text,
                "language": detected_language,
                "confidence": confidence,
            }
            
            self.logger.info("Audio transcribed",
                           text=transcribed_text[:50],
                           confidence=confidence)
            
            # Skip if no speech detected
            if not transcribed_text.strip():
                self.logger.warning("No speech detected in audio")
                return "", None, {**metadata, "error": "no_speech_detected"}
            
            # Step 2: Get conversation context
            conversation = self._get_or_create_conversation(call_sid)
            
            # Add user message to history
            conversation.add_message("user", transcribed_text)
            
            # Step 3: Generate AI response
            ai_response = await self.gpt_service.chat(
                message=transcribed_text,
                conversation_history=conversation.get_history()
            )
            
            metadata["response"] = {
                "text": ai_response,
                "model": self.gpt_service.model,
            }
            
            self.logger.info("AI response generated", response=ai_response[:50])
            
            # Add assistant response to history
            conversation.add_message("assistant", ai_response)
            
            # Step 4: Convert response to speech
            response_audio = await self.elevenlabs_service.generate_speech(
                text=ai_response,
            )
            
            metadata["tts"] = {
                "voice_id": self.elevenlabs_service.voice_id,
                "audio_size": len(response_audio),
            }
            
            self.logger.info("Response audio generated",
                           audio_size=len(response_audio))
            
            return transcribed_text, response_audio, metadata
            
        except Exception as e:
            self.logger.error("Audio processing failed", error=str(e))
            metadata["error"] = str(e)
            
            # Return error response
            error_response = "I apologize, but I'm experiencing technical difficulties. Could you please repeat that?"
            error_audio = await self.elevenlabs_service.generate_speech(error_response)
            
            return "", error_audio, metadata
    
    async def process_audio_simple(
        self,
        audio_data: bytes,
        call_sid: str,
        caller_number: str = None
    ) -> bytes:
        """
        Simplified audio processing that returns only the response audio.
        
        Args:
            audio_data: Raw audio bytes
            call_sid: Twilio call SID
            caller_number: Caller's phone number
            
        Returns:
            Response audio bytes
        """
        _, response_audio, _ = await self.process_audio(
            audio_data=audio_data,
            call_sid=call_sid,
            caller_number=caller_number
        )
        return response_audio or b""
    
    async def end_call(
        self, 
        call_sid: str,
        caller_number: str = None
    ) -> Dict:
        """
        End a call and generate summary.
        
        Args:
            call_sid: Twilio call SID
            caller_number: Caller's phone number
            
        Returns:
            Call summary and analytics
        """
        self.logger.info("Ending call", call_sid=call_sid[:10])
        
        conversation = self.conversations.get(call_sid)
        
        if not conversation:
            self.logger.warning("No conversation found for call", call_sid=call_sid[:10])
            return {
                "summary": "No conversation recorded",
                "sentiment": "unknown",
                "message_count": 0,
            }
        
        # Get full transcript
        transcript = conversation.get_full_transcript()
        
        # Generate summary
        summary = await self.gpt_service.summarize_call(
            conversation=transcript,
            caller_number=caller_number or "Unknown"
        )
        
        # Analyze sentiment
        sentiment_result = await self.gpt_service.analyze_sentiment(transcript)
        
        # Compile results
        result = {
            "call_sid": call_sid,
            "summary": summary,
            "sentiment": sentiment_result.get("sentiment", "unknown"),
            "sentiment_score": sentiment_result.get("score", 0.5),
            "sentiment_reason": sentiment_result.get("reason", ""),
            "message_count": conversation.message_count,
            "duration_seconds": conversation.duration,
            "transcript": transcript,
            "ended_at": datetime.now().isoformat(),
        }
        
        self.logger.info("Call ended",
                        summary=summary[:50],
                        sentiment=result["sentiment"])
        
        # Clean up conversation
        del self.conversations[call_sid]
        
        return result
    
    def get_conversation(self, call_sid: str) -> Optional[ConversationManager]:
        """
        Get conversation manager for a call.
        
        Args:
            call_sid: Twilio call SID
            
        Returns:
            ConversationManager or None
        """
        return self.conversations.get(call_sid)
    
    def get_all_active_calls(self) -> List[str]:
        """
        Get list of all active call SIDs.
        
        Returns:
            List of call SIDs
        """
        return list(self.conversations.keys())
    
    def update_system_prompt(self, prompt: str) -> None:
        """
        Update the system prompt for all future conversations.
        
        Args:
            prompt: New system prompt
        """
        self.gpt_service.update_system_prompt(prompt)
        self.logger.info("System prompt updated")
    
    def set_voice(self, voice_name: str) -> bool:
        """
        Change the TTS voice.
        
        Args:
            voice_name: Voice name or ID
            
        Returns:
            True if successful
        """
        return self.elevenlabs_service.set_voice(voice_name)


# Global agent instance (singleton pattern for FastAPI)
_agent_instance: Optional[CallingAgent] = None


def get_agent() -> CallingAgent:
    """
    Get or create the global CallingAgent instance.
    
    Returns:
        CallingAgent instance
    """
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = CallingAgent()
    return _agent_instance


def initialize_agent(
    whisper_model: str = "whisper-1",
    gpt_model: str = None,
    elevenlabs_voice: str = None,
    system_prompt: str = None,
) -> CallingAgent:
    """
    Initialize the global CallingAgent with custom settings.
    
    Args:
        whisper_model: Whisper model for STT
        gpt_model: GPT model for LLM
        elevenlabs_voice: Voice for TTS
        system_prompt: Custom system prompt
        
    Returns:
        Initialized CallingAgent
    """
    global _agent_instance
    _agent_instance = CallingAgent(
        whisper_model=whisper_model,
        gpt_model=gpt_model,
        elevenlabs_voice=elevenlabs_voice,
        system_prompt=system_prompt,
    )
    return _agent_instance
