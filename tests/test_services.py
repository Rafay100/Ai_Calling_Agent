"""
Tests for Services

Note: These tests mock external API calls to avoid using real API credits.
"""

import pytest
from unittest.mock import patch, MagicMock
import os


class TestWhisperService:
    """Tests for Whisper speech-to-text service."""

    @pytest.mark.asyncio
    async def test_transcribe(self, mock_env_vars):
        """Test audio transcription."""
        from services.whisper_service import WhisperService
        
        # Mock OpenAI client
        with patch('services.whisper_service.openai_client') as mock_client:
            mock_response = MagicMock()
            mock_response.text = "Hello world"
            mock_response.language = "en"
            mock_response.segments = [{"confidence": 0.95}]
            mock_client.audio.transcriptions.create.return_value = mock_response
            
            service = WhisperService()
            audio_data = b"fake_audio_data"
            
            text, language, confidence = await service.transcribe(audio_data)
            
            assert text == "Hello world"
            assert language == "en"
            assert confidence == 0.95

    @pytest.mark.asyncio
    async def test_transcribe_no_language(self, mock_env_vars):
        """Test transcription with auto language detection."""
        from services.whisper_service import WhisperService
        
        with patch('services.whisper_service.openai_client') as mock_client:
            mock_response = MagicMock()
            mock_response.text = "Hola mundo"
            mock_response.language = "es"
            mock_response.segments = []
            mock_client.audio.transcriptions.create.return_value = mock_response
            
            service = WhisperService()
            text, language, confidence = await service.transcribe(b"audio", language=None)
            
            assert language == "es"


class TestGPTService:
    """Tests for GPT language model service."""

    @pytest.mark.asyncio
    async def test_chat(self, mock_env_vars):
        """Test chat completion."""
        from services.gpt_service import GPTService
        
        with patch('services.gpt_service.openai_client') as mock_client:
            mock_response = MagicMock()
            mock_choice = MagicMock()
            mock_choice.message.content = "Hello! How can I help you?"
            mock_response.choices = [mock_choice]
            mock_client.chat.completions.create.return_value = mock_response
            
            service = GPTService()
            response = await service.chat("Hello")
            
            assert "Hello" in response or "help" in response.lower()

    @pytest.mark.asyncio
    async def test_chat_with_history(self, mock_env_vars):
        """Test chat with conversation history."""
        from services.gpt_service import GPTService
        
        with patch('services.gpt_service.openai_client') as mock_client:
            mock_response = MagicMock()
            mock_choice = MagicMock()
            mock_choice.message.content = "Sure, I can help with that."
            mock_response.choices = [mock_choice]
            mock_client.chat.completions.create.return_value = mock_response
            
            service = GPTService()
            history = [
                {"role": "user", "content": "What are your hours?"},
                {"role": "assistant", "content": "We're open 9-5."}
            ]
            response = await service.chat("Can I book an appointment?", history)
            
            assert response is not None

    @pytest.mark.asyncio
    async def test_summarize_call(self, mock_env_vars):
        """Test call summarization."""
        from services.gpt_service import GPTService
        
        with patch('services.gpt_service.openai_client') as mock_client:
            mock_response = MagicMock()
            mock_choice = MagicMock()
            mock_choice.message.content = "Customer called to inquire about services."
            mock_response.choices = [mock_choice]
            mock_client.chat.completions.create.return_value = mock_response
            
            service = GPTService()
            transcript = "Caller: Hello\nAssistant: Hi, how can I help?"
            summary = await service.summarize_call(transcript, "+1234567890")
            
            assert summary is not None
            assert len(summary) > 0

    @pytest.mark.asyncio
    async def test_analyze_sentiment(self, mock_env_vars):
        """Test sentiment analysis."""
        from services.gpt_service import GPTService
        
        with patch('services.gpt_service.openai_client') as mock_client:
            mock_response = MagicMock()
            mock_choice = MagicMock()
            mock_choice.message.content = '{"sentiment": "positive", "score": 0.8, "reason": "Friendly tone"}'
            mock_response.choices = [mock_choice]
            mock_client.chat.completions.create.return_value = mock_response
            
            service = GPTService()
            result = await service.analyze_sentiment("Great service, thank you!")
            
            assert "sentiment" in result
            assert "score" in result


class TestElevenLabsService:
    """Tests for ElevenLabs text-to-speech service."""

    @pytest.mark.asyncio
    async def test_generate_speech(self, mock_env_vars):
        """Test speech generation."""
        from services.elevenlabs_service import ElevenLabsService
        
        with patch('services.elevenlabs_service.elevenlabs_client') as mock_client:
            mock_audio = iter([b"fake_audio_chunk"])
            mock_client.generate.return_value = mock_audio
            
            service = ElevenLabsService()
            audio = await service.generate_speech("Hello world")
            
            assert isinstance(audio, bytes)
            assert len(audio) > 0

    def test_get_available_voices(self, mock_env_vars):
        """Test getting available voices."""
        from services.elevenlabs_service import ElevenLabsService
        
        service = ElevenLabsService()
        voices = service.get_available_voices()
        
        assert "rachel" in voices
        assert "josh" in voices
        assert "adam" in voices

    def test_set_voice(self, mock_env_vars):
        """Test setting voice by name."""
        from services.elevenlabs_service import ElevenLabsService
        
        service = ElevenLabsService()
        result = service.set_voice("josh")
        
        assert result is True
        assert service.voice_id == service.VOICES["josh"]["id"]

    def test_set_voice_invalid(self, mock_env_vars):
        """Test setting invalid voice."""
        from services.elevenlabs_service import ElevenLabsService
        
        service = ElevenLabsService()
        result = service.set_voice("invalid_voice")
        
        assert result is False
