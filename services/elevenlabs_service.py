"""
ElevenLabs Text-to-Speech Service

This module handles conversion of text to natural-sounding speech using ElevenLabs API.
It supports multiple voices and provides high-quality audio output.
"""

import os
import base64
from typing import Optional, Dict
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv
import structlog

# Load environment variables
load_dotenv()

# Initialize logger
logger = structlog.get_logger()

# Initialize ElevenLabs client with explicit httpx configuration
import httpx
elevenlabs_client = ElevenLabs(
    api_key=os.getenv("ELEVENLABS_API_KEY"),
    httpx_client=httpx.Client(verify=True, trust_env=True)
)


class ElevenLabsService:
    """
    Service for converting text to speech using ElevenLabs.
    
    Features:
    - Multiple voice options
    - High-quality audio output
    - Streaming support
    - Voice cloning capabilities
    """
    
    # Default voice configurations
    VOICES = {
        "rachel": {
            "id": "21m00Tcm4TlvDq8ikWAM",
            "name": "Rachel",
            "description": "Professional, warm female voice"
        },
        "josh": {
            "id": "TxGEqnHWrfWFTfGW9XjX",
            "name": "Josh",
            "description": "Deep, authoritative male voice"
        },
        "adam": {
            "id": "pNInz6obpgDQGcFmaJgB",
            "name": "Adam",
            "description": "Friendly, conversational male voice"
        },
        "antoni": {
            "id": "ErXwobaYiN019PkySvjV",
            "name": "Antoni",
            "description": "Smooth, articulate male voice"
        },
        "ella": {
            "id": "jBpfuIE2acCO8ZX3wTGU",
            "name": "Ella",
            "description": "Warm, friendly female voice"
        },
        "sam": {
            "id": "yoZ06aMxZJJ28mfd3POQ",
            "name": "Sam",
            "description": "Serious, confident male voice"
        }
    }
    
    def __init__(
        self, 
        voice_id: str = None,
        model_id: str = "eleven_monolingual_v1",
        stability: float = 0.5,
        similarity_boost: float = 0.75
    ):
        """
        Initialize the ElevenLabs service.
        
        Args:
            voice_id: Voice ID to use (default from env or 'rachel')
            model_id: ElevenLabs model ID
            stability: Voice stability (0.0-1.0, higher = more stable)
            similarity_boost: Voice similarity boost (0.0-1.0)
        """
        # Get voice ID from config or use default
        voice_config = os.getenv("ELEVENLABS_VOICE_ID", "rachel").lower()
        self.voice_id = voice_id or self.VOICES.get(voice_config, {}).get(
            "id", "21m00Tcm4TlvDq8ikWAM"
        )
        self.model_id = model_id
        self.stability = stability
        self.similarity_boost = similarity_boost
        self.logger = logger.bind(service="elevenlabs")
    
    async def generate_speech(
        self, 
        text: str, 
        voice_id: Optional[str] = None
    ) -> bytes:
        """
        Generate speech audio from text.
        
        Args:
            text: Text to convert to speech
            voice_id: Optional voice ID override
            
        Returns:
            Audio bytes (MP3 format)
        """
        self.logger.info("Generating speech",
                        text_length=len(text),
                        voice_id=voice_id or self.voice_id)
        
        try:
            # Generate audio using ElevenLabs API
            audio = elevenlabs_client.generate(
                text=text,
                voice=voice_id or self.voice_id,
                model=self.model_id,
            )
            
            # Collect audio bytes
            audio_bytes = b''.join(audio)
            
            self.logger.info("Speech generated successfully",
                           audio_size=len(audio_bytes))
            
            return audio_bytes
            
        except Exception as e:
            self.logger.error("Speech generation failed", error=str(e))
            raise Exception(f"ElevenLabs TTS failed: {str(e)}")
    
    async def generate_speech_streaming(
        self, 
        text: str, 
        voice_id: Optional[str] = None
    ):
        """
        Generate speech with streaming output.
        
        Args:
            text: Text to convert to speech
            voice_id: Optional voice ID override
            
        Yields:
            Audio chunks as they arrive
        """
        self.logger.info("Generating streaming speech", text_length=len(text))
        
        try:
            stream = elevenlabs_client.generate(
                text=text,
                voice=voice_id or self.voice_id,
                model=self.model_id,
                stream=True,
            )
            
            for chunk in stream:
                yield chunk
                
        except Exception as e:
            self.logger.error("Streaming speech generation failed", error=str(e))
            raise
    
    async def generate_speech_with_settings(
        self,
        text: str,
        voice_id: Optional[str] = None,
        stability: Optional[float] = None,
        similarity_boost: Optional[float] = None,
        style: Optional[float] = None,
        use_speaker_boost: bool = True
    ) -> bytes:
        """
        Generate speech with custom voice settings.
        
        Args:
            text: Text to convert to speech
            voice_id: Voice ID to use
            stability: Voice stability (0.0-1.0)
            similarity_boost: Similarity boost (0.0-1.0)
            style: Style exaggeration (0.0-1.0)
            use_speaker_boost: Enable speaker boost
            
        Returns:
            Audio bytes
        """
        self.logger.info("Generating speech with custom settings")
        
        try:
            audio = elevenlabs_client.text_to_speech.convert(
                voice_id=voice_id or self.voice_id,
                model_id=self.model_id,
                text=text,
                voice_settings={
                    "stability": stability or self.stability,
                    "similarity_boost": similarity_boost or self.similarity_boost,
                    "style": style,
                    "use_speaker_boost": use_speaker_boost,
                }
            )
            
            audio_bytes = audio if isinstance(audio, bytes) else b''.join(audio)
            return audio_bytes
            
        except Exception as e:
            self.logger.error("Custom speech generation failed", error=str(e))
            raise
    
    def get_available_voices(self) -> Dict[str, Dict]:
        """
        Get list of available voices.
        
        Returns:
            Dictionary of voice configurations
        """
        return self.VOICES.copy()
    
    def set_voice(self, voice_name: str) -> bool:
        """
        Set the voice to use by name.
        
        Args:
            voice_name: Name of the voice (e.g., 'rachel', 'josh')
            
        Returns:
            True if voice was set successfully
        """
        voice_name = voice_name.lower()
        if voice_name in self.VOICES:
            self.voice_id = self.VOICES[voice_name]["id"]
            self.logger.info("Voice changed", voice=voice_name)
            return True
        
        # Try to use as direct voice ID
        if voice_name.startswith("voice_") or len(voice_name) == 20:
            self.voice_id = voice_name
            self.logger.info("Voice ID set directly", voice_id=voice_name[:10])
            return True
        
        self.logger.warning("Unknown voice", voice=voice_name)
        return False
    
    async def get_voice_info(self, voice_id: Optional[str] = None) -> Dict:
        """
        Get information about a voice.
        
        Args:
            voice_id: Voice ID to get info for
            
        Returns:
            Voice information dictionary
        """
        vid = voice_id or self.voice_id
        
        # Check local cache first
        for name, info in self.VOICES.items():
            if info["id"] == vid:
                return {"name": name, **info}
        
        # Try to fetch from API
        try:
            voice = elevenlabs_client.voices.get_voice(voice_id=vid)
            return {
                "id": voice.voice_id,
                "name": voice.name,
                "category": voice.category,
            }
        except Exception as e:
            self.logger.error("Failed to get voice info", error=str(e))
            return {"id": vid, "name": "Unknown", "error": str(e)}
    
    @staticmethod
    def audio_to_base64(audio_bytes: bytes) -> str:
        """
        Convert audio bytes to base64 string.
        
        Args:
            audio_bytes: Raw audio bytes
            
        Returns:
            Base64 encoded string
        """
        return base64.b64encode(audio_bytes).decode('utf-8')
    
    @staticmethod
    def base64_to_audio(base64_string: str) -> bytes:
        """
        Convert base64 string to audio bytes.
        
        Args:
            base64_string: Base64 encoded audio
            
        Returns:
            Raw audio bytes
        """
        return base64.b64decode(base64_string)
