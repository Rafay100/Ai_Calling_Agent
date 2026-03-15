# 🚀 How to Start the AI Calling Agent

## ✅ Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
cd D:\Ai_Calling_Agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install all dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment
```bash
# Copy the environment template
copy .env.example .env

# Edit .env file with your API keys
notepad .env
```

**Required API Keys in `.env`:**
```ini
# OpenAI - Get from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-actual-key-here

# ElevenLabs - Get from: https://elevenlabs.io/app/settings
ELEVENLABS_API_KEY=your-actual-key-here

# Twilio - Get from: https://console.twilio.com
TWILIO_ACCOUNT_SID=AC-your-actual-sid
TWILIO_AUTH_TOKEN=your-actual-token
TWILIO_PHONE_NUMBER=+1234567890

# Database (PostgreSQL)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_calling_agent
```

### Step 3: Create Database & Start
```bash
# Create PostgreSQL database
createdb ai_calling_agent

# OR using psql:
psql -U postgres -c "CREATE DATABASE ai_calling_agent;"

# Start the application
start.bat
```

**OR manually:**
```bash
uvicorn app.main:app --reload
```

---

## 📋 Verification

Once running, verify it's working:

1. **Health Check**: http://localhost:8000/health
2. **API Documentation**: http://localhost:8000/docs
3. **Readiness Check**: http://localhost:8000/ready

You should see:
```json
{"status": "healthy", "service": "ai-calling-agent"}
```

---

## 🐳 Alternative: Docker (Easiest)

If you have Docker installed:

```bash
cd D:\Ai_Calling_Agent\docker
docker-compose up -d
```

This starts everything automatically (app + database).

Access points:
- **API**: http://localhost:8000
- **pgAdmin**: http://localhost:5050 (admin@example.com / admin)

---

## 🔧 Troubleshooting

### "Database connection refused"
```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Or restart PostgreSQL service
# Windows: Services > PostgreSQL > Restart
```

### "Module not found" errors
```bash
# Make sure you're in the project directory
cd D:\Ai_Calling_Agent

# Make sure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "API key error"
- Check `.env` file has correct keys (no extra spaces)
- Verify API keys are valid and have credits
- Restart the application after changing `.env`

---

## 📞 Twilio Setup (After App is Running)

1. **Install ngrok** (if not installed):
   ```bash
   # Download from: https://ngrok.com/download
   ```

2. **Run ngrok**:
   ```bash
   ngrok http 8000
   ```

3. **Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

4. **Configure Twilio**:
   - Go to [Twilio Console](https://console.twilio.com)
   - Select your phone number
   - Set **Voice Webhook** to: `https://YOUR-NGROK-URL.ngrok.io/api/voice`
   - Set **Status Callback** to: `https://YOUR-NGROK-URL.ngrok.io/api/voice/status`
   - Save

5. **Test**: Call your Twilio phone number!

---

## 📊 Project Structure (Fixed)

```
Ai_Calling_Agent/
├── app/
│   └── main.py              # FastAPI entry point ✅
├── agents/
│   └── calling_agent.py     # AI agent orchestration ✅
├── services/
│   ├── whisper_service.py   # Speech-to-Text ✅
│   ├── gpt_service.py       # LLM processing ✅
│   └── elevenlabs_service.py # Text-to-Speech ✅
├── routes/
│   ├── voice_routes.py      # Twilio webhooks ✅
│   ├── analytics_routes.py  # Analytics endpoints ✅
│   └── call_routes.py       # Call management ✅
├── database/
│   ├── config.py            # Database config ✅
│   └── models.py            # SQLAlchemy models ✅
├── docker/
│   └── docker-compose.yml   # Docker setup ✅
├── .env                     # Your API keys ⚠️ CREATE THIS
├── .env.example             # Template
├── requirements.txt         # Dependencies ✅
├── start.bat                # Quick start script ✅ NEW
└── SETUP_GUIDE.md           # This file ✅
```

---

## 🎯 Next Steps

1. ✅ Start the application
2. ✅ Verify health check works
3. ⏳ Set up ngrok for Twilio
4. ⏳ Configure Twilio webhook
5. ⏳ Test with a phone call
6. 📊 View analytics at `/api/analytics`

---

**Need help?** Check the full README.md for detailed documentation.
