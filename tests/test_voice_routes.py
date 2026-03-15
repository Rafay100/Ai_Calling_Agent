"""
Tests for Voice Endpoints
"""

import pytest
from database.models import Call


class TestVoiceEndpoints:
    """Test voice webhook endpoints."""

    def test_voice_test_endpoint(self, client):
        """Test the voice test endpoint."""
        response = client.get("/api/voice/test")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "endpoints" in data

    def test_handle_incoming_call(self, client):
        """Test handling incoming call webhook."""
        # Simulate Twilio webhook
        response = client.post(
            "/api/voice",
            data={
                "CallSid": "CA123456789",
                "From": "+1234567890",
                "To": "+1987654321",
                "Direction": "inbound",
            }
        )
        # Should return TwiML response
        assert response.status_code == 200
        assert "application/xml" in response.headers["content-type"]

    def test_call_status_update(self, client, db_session, sample_call_data):
        """Test call status update webhook."""
        # First create a call
        call = Call(**sample_call_data)
        db_session.add(call)
        db_session.commit()

        # Then update status
        response = client.post(
            "/api/voice/status",
            data={
                "CallSid": call.call_sid,
                "CallStatus": "completed",
                "CallDuration": "120",
            }
        )
        assert response.status_code == 200

    def test_process_speech(self, client):
        """Test speech processing endpoint."""
        response = client.post(
            "/api/voice/process",
            data={
                "CallSid": "CA123456789",
                "caller": "+1234567890",
                "SpeechResult": "Hello, I need help",
            }
        )
        # Should return TwiML response
        assert response.status_code == 200
        assert "application/xml" in response.headers["content-type"]

    def test_handle_no_input(self, client):
        """Test no input handler."""
        response = client.post(
            "/api/voice/no-input",
            data={"CallSid": "CA123456789"}
        )
        assert response.status_code == 200
        assert "application/xml" in response.headers["content-type"]
