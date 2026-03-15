# Quick Start Guide

Get your AI Calling Agent running in 5 minutes!

---

**Built by Rafay - AI Engineer**

---

## Prerequisites

- Python 3.11+
- PostgreSQL
- API Keys (OpenAI, ElevenLabs, Twilio)

## Step 1: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
# Required: OPENAI_API_KEY, ELEVENLABS_API_KEY, TWILIO_*
```

## Step 2: Set Up Database

```bash
# Create database
createdb ai_calling_agent

# Or using psql
psql -U postgres -c "CREATE DATABASE ai_calling_agent;"
```

## Step 3: Install & Run

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
uvicorn app.main:app --reload
```

## Step 4: Expose to Internet

```bash
# In a new terminal, run ngrok
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
```

## Step 5: Configure Twilio

1. Go to [Twilio Console](https://console.twilio.com)
2. Select your phone number
3. Set Voice Webhook to: `https://YOUR-NGROK-URL.ngrok.io/api/voice`
4. Set Status Callback to: `https://YOUR-NGROK-URL.ngrok.io/api/voice/status`
5. Save configuration

## Step 6: Test It!

📞 Call your Twilio phone number and talk to your AI agent!

## Verify It's Working

```bash
# Check health
curl http://localhost:8000/health

# View analytics
curl http://localhost:8000/api/analytics

# Open API docs
open http://localhost:8000/docs
```

## Using Docker (Alternative)

```bash
cd docker

# Start everything
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop
docker-compose down
```

## Common Issues

| Issue | Solution |
|-------|----------|
| Database connection error | Check DATABASE_URL in .env |
| Twilio webhook failed | Verify ngrok URL is correct |
| API key errors | Check keys in .env file |
| Port already in use | Change PORT in .env |

## Next Steps

- Customize the AI agent's system prompt in `services/gpt_service.py`
- Change the voice in `.env` (ELEVENLABS_VOICE_ID)
- View call analytics at `/api/analytics`
- Deploy to production using Docker

---

For detailed documentation, see [README.md](README.md)
