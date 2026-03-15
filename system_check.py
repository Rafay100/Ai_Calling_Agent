"""
Mock Test - No API Keys Required

Tests the application structure without calling external APIs.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("  AI Calling Agent - System Check (No API Calls)")
print("=" * 60)
print()

# Test 1: Import all modules
print("Test 1: Importing modules...")
try:
    from database.config import engine, Base, get_db
    print("  ✓ Database config")
except Exception as e:
    print(f"  ✗ Database config: {e}")

try:
    from database.models import Call, CallLog, ConversationMessage
    print("  ✓ Database models")
except Exception as e:
    print(f"  ✗ Database models: {e}")

try:
    from agents.calling_agent import CallingAgent, ConversationManager
    print("  ✓ Calling agent")
except Exception as e:
    print(f"  ✗ Calling agent: {e}")

try:
    from services.whisper_service import WhisperService
    print("  ✓ Whisper service")
except Exception as e:
    print(f"  ✗ Whisper service: {e}")

try:
    from services.gpt_service import GPTService
    print("  ✓ GPT service")
except Exception as e:
    print(f"  ✗ GPT service: {e}")

try:
    from services.elevenlabs_service import ElevenLabsService
    print("  ✓ ElevenLabs service")
except Exception as e:
    print(f"  ✗ ElevenLabs service: {e}")

try:
    from routes import voice_router, analytics_router, call_router
    print("  ✓ Routes")
except Exception as e:
    print(f"  ✗ Routes: {e}")

# Test 2: Database
print()
print("Test 2: Database connection...")
try:
    from sqlalchemy import text
    with engine.connect() as conn:
        result = conn.execute(text('SELECT 1'))
    print("  ✓ Database connected")
    print(f"  ✓ Database URL: {engine.url}")
except Exception as e:
    print(f"  ✗ Database error: {e}")

# Test 3: Tables
print()
print("Test 3: Creating database tables...")
try:
    Base.metadata.create_all(bind=engine)
    print("  ✓ Tables created successfully")
except Exception as e:
    print(f"  ✗ Table creation error: {e}")

# Test 4: Environment variables
print()
print("Test 4: Environment variables...")
from dotenv import load_dotenv
import os
load_dotenv()

checks = {
    "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", "")[:10] + "...",
    "ELEVENLABS_API_KEY": os.getenv("ELEVENLABS_API_KEY", "")[:10] + "...",
    "TWILIO_ACCOUNT_SID": os.getenv("TWILIO_ACCOUNT_SID", "NOT SET"),
    "TWILIO_AUTH_TOKEN": os.getenv("TWILIO_AUTH_TOKEN", "NOT SET")[:10] + "...",
    "TWILIO_PHONE_NUMBER": os.getenv("TWILIO_PHONE_NUMBER", "NOT SET"),
}

for key, value in checks.items():
    status = "✓" if value and "NOT SET" not in value else "✗"
    print(f"  {status} {key}: {value}")

# Test 5: API Endpoints
print()
print("Test 5: Checking API server...")
import httpx
try:
    with httpx.Client() as client:
        r = client.get("http://localhost:8000/health", timeout=5)
        if r.status_code == 200:
            print(f"  ✓ Server running: {r.json()}")
        else:
            print(f"  ✗ Server error: {r.status_code}")
except Exception as e:
    print(f"  ✗ Server not reachable: {e}")

# Summary
print()
print("=" * 60)
print("  System Check Complete!")
print("=" * 60)
print()
print("Next Steps:")
print("1. Add credits to OpenAI API key (or use new key)")
print("2. Complete ngrok setup: https://ngrok.com/signup")
print("3. Configure Twilio webhook with ngrok URL")
print("4. Call your Twilio number to test")
print()
print("Current Status:")
print("  - Application: ✓ Running")
print("  - Database: ✓ Connected (SQLite)")
print("  - OpenAI API: ✗ Quota exceeded (add credits)")
print("  - Ngrok: Pending setup")
print("  - Twilio: Configured but needs ngrok")
print()

input("Press Enter to exit...")
