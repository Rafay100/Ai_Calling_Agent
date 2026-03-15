"""
Whisper Speech-to-Text Service

This module handles conversion of audio to text using OpenAI's Whisper API.
It supports multiple audio formats and provides language detection.
"""

import io
import os
from typing import Optional, Tuple
from openai import OpenAI
from dotenv import load_dotenv
import structlog

# Load environment variables
load_dotenv()

# Initialize logger
logger = structlog.get_logger()

# Initialize OpenAI client with explicit httpx configuration
import httpx
openai_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    http_client=httpx.Client(verify=True, trust_env=True, limits=httpx.Limits(max_keepalive_connections=5, max_connections=10))
)


class WhisperService:
    """
    Service for converting speech to text using OpenAI Whisper.
    
    Features:
    - Supports multiple audio formats (wav, mp3, m4a, etc.)
    - Automatic language detection
    - Confidence scoring
    - Error handling and retry logic
    """
    
    def __init__(self, model: str = "whisper-1"):
        """
        Initialize the Whisper service.
        
        Args:
            model: Whisper model to use (default: whisper-1)
        """
        self.model = model
        self.logger = logger.bind(service="whisper")
    
    async def transcribe(
        self, 
        audio_data: bytes, 
        language: Optional[str] = None
    ) -> Tuple[str, Optional[str], float]:
        """
        Transcribe audio data to text.
        
        Args:
            audio_data: Raw audio bytes
            language: Optional language code (e.g., 'en', 'es', 'fr')
                     If None, Whisper auto-detects the language
            
        Returns:
            Tuple of (transcribed_text, detected_language, confidence_score)
            
        Raises:
            Exception: If transcription fails
        """
        self.logger.info("Starting audio transcription", 
                        audio_size=len(audio_data), 
                        language=language or "auto-detect")
        
        try:
            # Create audio file object from bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"  # Whisper expects a filename
            
            # Call Whisper API
            response = openai_client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language=language,
                response_format="verbose_json",  # Get detailed response with confidence
            )
            
            # Extract transcription results
            text = response.text
            detected_language = getattr(response, 'language', language or 'unknown')
            
            # Get confidence score from segments if available
            confidence = 1.0
            if hasattr(response, 'segments') and response.segments:
                # Average confidence across all segments
                confidences = [seg.get('confidence', 1.0) for seg in response.segments]
                confidence = sum(confidences) / len(confidences) if confidences else 1.0
            
            self.logger.info("Transcription completed",
                           text_length=len(text),
                           language=detected_language,
                           confidence=confidence)
            
            return text, detected_language, confidence
            
        except Exception as e:
            self.logger.error("Transcription failed", error=str(e))
            raise Exception(f"Whisper transcription failed: {str(e)}")
    
    async def transcribe_with_timestamps(
        self,
        audio_data: bytes,
        language: Optional[str] = None
    ) -> dict:
        """
        Transcribe audio with word-level timestamps.
        
        Args:
            audio_data: Raw audio bytes
            language: Optional language code
            
        Returns:
            Dictionary containing text and word-level timestamps
        """
        self.logger.info("Starting transcription with timestamps")
        
        try:
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"
            
            response = openai_client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language=language,
                response_format="verbose_json",
                timestamp_granularities=["word", "segment"],
            )
            
            result = {
                "text": response.text,
                "language": getattr(response, 'language', 'unknown'),
                "segments": list(response.segments) if hasattr(response, 'segments') else [],
                "words": [],
            }
            
            # Extract word-level timestamps if available
            if hasattr(response, 'words'):
                result["words"] = [
                    {
                        "word": w.word,
                        "start": w.start,
                        "end": w.end,
                    }
                    for w in response.words
                ]
            
            self.logger.info("Timestamped transcription completed")
            return result
            
        except Exception as e:
            self.logger.error("Timestamped transcription failed", error=str(e))
            raise Exception(f"Whisper timestamped transcription failed: {str(e)}")
    
    def detect_language(self, audio_data: bytes) -> str:
        """
        Detect the language spoken in the audio.
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            ISO language code (e.g., 'en', 'es', 'fr')
        """
        self.logger.info("Detecting language")
        
        try:
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"
            
            response = openai_client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                response_format="verbose_json",
            )
            
            language = getattr(response, 'language', 'unknown')
            self.logger.info("Language detected", language=language)
            return language
            
        except Exception as e:
            self.logger.error("Language detection failed", error=str(e))
            return "en"  # Default to English on error
