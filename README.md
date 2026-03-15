# AI Voice Calling Agent

A production-ready AI-powered voice calling agent that answers phone calls and converses naturally with callers using state-of-the-art AI technologies.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running Locally](#running-locally)
- [Docker Deployment](#docker-deployment)
- [Twilio Integration](#twilio-integration)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## 🎯 Overview

This AI Calling Agent provides a complete solution for automated phone call handling. When someone calls your Twilio phone number, the system:

1. **Answers the call** via Twilio Voice API
2. **Transcribes speech** to text using OpenAI Whisper
3. **Processes the conversation** using GPT-4/GPT-4o
4. **Generates natural speech** responses using ElevenLabs
5. **Stores call data** in PostgreSQL for analytics
6. **Creates summaries** and sentiment analysis after each call

### Use Cases

- Customer support automation
- Appointment scheduling
- FAQ answering
- Lead qualification
- After-hours call handling

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         AI Calling Agent System                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌──────────┐     ┌─────────────┐     ┌─────────────────────────────┐   │
│  │  Caller  │────▶│   Twilio    │────▶│      FastAPI Backend        │   │
│  │          │◀────│  Voice API  │◀────│  (AI Calling Agent)         │   │
│  └──────────┘     └─────────────┘     └──────────────┬──────────────┘   │
│                                                       │                  │
│                    ┌──────────────────────────────────┼──────────────┐  │
│                    │                                  │              │  │
│                    ▼                                  ▼              ▼  │
│           ┌────────────────┐              ┌────────────────┐ ┌──────────┐│
│           │ OpenAI Whisper │              │  OpenAI GPT-4  │ │ElevenLabs││
│           │  (Speech-to-   │              │    (LLLM)      │ │  (TTS)   ││
│           │     Text)      │              │                │ │          ││
│           └────────────────┘              └────────────────┘ └──────────┘│
│                    │                                  │              │   │
│                    └──────────────────────────────────┼──────────────┘   │
│                                                       │                  │
│                                                       ▼                  │
│                                              ┌────────────────┐          │
│                                              │  PostgreSQL    │          │
│                                              │   Database     │          │
│                                              └────────────────┘          │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Call Flow Diagram

```
┌─────┐    ┌─────────┐    ┌──────────┐    ┌────────┐    ┌──────────┐    ┌────────┐
│Call │    │ Twilio  │    │ Whisper  │    │  GPT-4 │    │ElevenLabs│    │Database│
│Start│───▶│ Webhook │───▶│   STT    │───▶│  LLM   │───▶│   TTS    │───▶│  Log   │
└─────┘    └─────────┘    └──────────┘    └────────┘    └──────────┘    └────────┘
              │                                                      │
              │◀───────────────── Audio Response ────────────────────│
              │                                                      │
              ▼                                                      ▼
         ┌─────────┐                                           ┌──────────┐
         │  Play   │                                           │ Summary  │
         │  Audio  │                                           │&Sentiment│
         └─────────┘                                           └──────────┘
```

## ✨ Features

### Core Features

- **📞 Voice Call Handling**: Full Twilio Voice API integration
- **🎤 Speech-to-Text**: OpenAI Whisper for accurate transcription
- **🧠 AI Conversation**: GPT-4/GPT-4o for natural conversations
- **🔊 Text-to-Speech**: ElevenLabs for realistic voice synthesis
- **💾 Data Persistence**: PostgreSQL for call logs and analytics
- **📊 Analytics Dashboard**: Call statistics and sentiment tracking

### Advanced Features

- **Conversation Memory**: Maintains context throughout the call
- **Auto Summarization**: AI-generated call summaries
- **Sentiment Analysis**: Detect caller sentiment (positive/neutral/negative)
- **Multi-language Support**: Whisper auto-detects spoken language
- **Error Handling**: Robust error recovery and logging
- **Health Checks**: Built-in monitoring endpoints

## 📦 Prerequisites

### Required Accounts

1. **OpenAI Account** - For Whisper and GPT-4
   - Get API key at: https://platform.openai.com/api-keys
   
2. **ElevenLabs Account** - For Text-to-Speech
   - Get API key at: https://elevenlabs.io/app/settings
   
3. **Twilio Account** - For Phone Calls
   - Get credentials at: https://console.twilio.com

### Software Requirements

- Python 3.11 or higher
- PostgreSQL 15 or higher
- Docker & Docker Compose (optional)
- ngrok (for local testing with Twilio)

## 🚀 Installation

### Option 1: Local Installation

#### Step 1: Clone the Repository

```bash
cd Ai_Calling_Agent
```

#### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 4: Set Up PostgreSQL

```bash
# Create database
createdb ai_calling_agent

# Or using psql
psql -U postgres
CREATE DATABASE ai_calling_agent;
\q
```

### Option 2: Docker Installation

```bash
# Build and run with Docker Compose
cd docker
docker-compose up -d
```

## ⚙️ Configuration

### Environment Variables

Copy the example environment file and configure:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```ini
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# ElevenLabs Configuration
ELEVENLABS_API_KEY=your-elevenlabs-api-key-here
ELEVENLABS_VOICE_ID=rachel

# Twilio Configuration
TWILIO_ACCOUNT_SID=AC-your-account-sid-here
TWILIO_AUTH_TOKEN=your-twilio-auth-token-here
TWILIO_PHONE_NUMBER=+1234567890

# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ai_calling_agent

# Application Settings
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=development
GPT_MODEL=gpt-4o
```

### Voice Options

| Voice | ID | Description |
|-------|-----|-------------|
| Rachel | `rachel` | Professional, warm female voice (default) |
| Josh | `josh` | Deep, authoritative male voice |
| Adam | `adam` | Friendly, conversational male voice |
| Antoni | `antoni` | Smooth, articulate male voice |
| Ella | `ella` | Warm, friendly female voice |
| Sam | `sam` | Serious, confident male voice |

## 🏃 Running Locally

### Start the Application

```bash
# Make sure you're in the project root
cd Ai_Calling_Agent

# Run with uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Verify It's Running

Open your browser to:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Expose to Internet (for Twilio)

```bash
# Install ngrok if you haven't
# Download from: https://ngrok.com/

# Run ngrok
ngrok http 8000
```

Note the ngrok URL (e.g., `https://abc123.ngrok.io`)

## 🐳 Docker Deployment

### Build and Run

```bash
cd docker

# Build and start all services
docker-compose up -d --build

# View logs
docker-compose logs -f app

# Stop all services
docker-compose down
```

### Development Mode

```bash
# Run with hot reload and pgAdmin
docker-compose --profile dev --profile tools up -d
```

Access points:
- **API**: http://localhost:8000
- **pgAdmin**: http://localhost:5050 (email: admin@example.com, password: admin)
- **ngrok Dashboard**: http://localhost:4040

### Production Deployment

```bash
# Build production image
docker build -f docker/Dockerfile -t ai-calling-agent:latest ..

# Run production container
docker run -d \
  --name ai-calling-agent \
  -p 8000:8000 \
  --env-file .env \
  ai-calling-agent:latest
```

## 📞 Twilio Integration

### Step 1: Configure Twilio Webhook

1. Log in to [Twilio Console](https://console.twilio.com)
2. Go to **Phone Numbers** → **Manage** → **Active Numbers**
3. Click on your phone number
4. Under **Voice & Fax** → **Voice Configuration**:
   - Select **Webhook**
   - Enter your ngrok/production URL: `https://your-url.ngrok.io/api/voice`
   - Select **HTTP POST**
5. Click **Save**

### Step 2: Configure Status Callback

For call status updates and summaries:

1. In the same phone number configuration
2. Set **Status Callback URL**: `https://your-url.ngrok.io/api/voice/status`
3. Enable all status events

### Step 3: Test the Integration

1. Call your Twilio phone number
2. The AI agent should answer with: "Hello! Thank you for calling..."
3. Speak naturally and have a conversation
4. After hanging up, check the database for the call summary

### Step 4: Verify Call Logs

```bash
# Get call analytics
curl http://localhost:8000/api/analytics

# Get specific call summary
curl http://localhost:8000/api/call/summary?call_id=1
```

## 📚 API Documentation

### Endpoints

#### Voice Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/voice` | Twilio webhook for incoming calls |
| POST | `/api/voice/process` | Process speech input |
| POST | `/api/voice/status` | Call status updates |
| GET | `/api/voice/test` | Test endpoint |

#### Analytics Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics` | Full analytics dashboard |
| GET | `/api/analytics/calls` | List all calls |
| GET | `/api/analytics/calls/{call_id}` | Call details |
| GET | `/api/analytics/summary` | Quick summary stats |
| GET | `/api/analytics/sentiment/trend` | Sentiment over time |

#### Call Management Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/call/summary` | Get call summary |
| POST | `/api/call/summary/regenerate` | Regenerate summary |
| GET | `/api/call/{call_sid}` | Get call by Twilio SID |
| DELETE | `/api/call/{call_id}` | Delete call record |
| GET | `/api/call` | List calls with filters |

#### Health Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info |
| GET | `/health` | Health check |
| GET | `/ready` | Readiness check |

### Example API Calls

```bash
# Get analytics for last 30 days
curl "http://localhost:8000/api/analytics?days=30"

# Get call summary by ID
curl "http://localhost:8000/api/call/summary?call_id=1"

# List recent calls
curl "http://localhost:8000/api/call?limit=10"

# Filter calls by status
curl "http://localhost:8000/api/call?status=completed"
```

## 🧪 Testing

### Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=app --cov-report=html
```

### Manual Testing

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test analytics endpoint
curl http://localhost:8000/api/analytics

# Test voice endpoint (simulates Twilio)
curl -X POST http://localhost:8000/api/voice \
  -d "CallSid=CA123&From=+1234567890&To=+1987654321"
```

## 🔧 Troubleshooting

### Common Issues

#### 1. "Connection refused" to database

```bash
# Check PostgreSQL is running
docker-compose ps

# Or locally
pg_isready -h localhost -p 5432

# Restart database
docker-compose restart db
```

#### 2. Twilio webhook not receiving calls

- Verify ngrok is running: `ngrok http 8000`
- Check webhook URL in Twilio console matches ngrok URL
- Ensure URL uses `https://` not `http://`
- Check firewall settings

#### 3. API key errors

- Verify all API keys in `.env` file
- Check API key permissions and quotas
- Ensure no extra whitespace in keys

#### 4. Audio quality issues

- Check audio format (Twilio sends μ-law)
- Verify ElevenLabs voice ID is valid
- Check network latency

### Logs

```bash
# Docker logs
docker-compose logs -f app

# Application logs (structured JSON)
tail -f logs/app.log | jq
```

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
export ENVIRONMENT=development

# Run with verbose output
uvicorn app.main:app --reload --log-level debug
```

## 📊 Project Structure

```
ai-calling-agent/
├── app/
│   └── main.py              # FastAPI application entry point
├── agents/
│   └── calling_agent.py     # Main AI agent orchestration
├── services/
│   ├── whisper_service.py   # Speech-to-Text (OpenAI)
│   ├── gpt_service.py       # LLM processing (GPT-4)
│   └── elevenlabs_service.py # Text-to-Speech
├── routes/
│   ├── voice_routes.py      # Twilio webhook handlers
│   ├── analytics_routes.py  # Analytics endpoints
│   └── call_routes.py       # Call management
├── database/
│   ├── config.py            # Database configuration
│   └── models.py            # SQLAlchemy models
├── docker/
│   ├── Dockerfile           # Production Docker image
│   ├── docker-compose.yml   # Docker Compose configuration
│   └── init.sql             # Database initialization
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## 🔒 Security Considerations

- Never commit `.env` file with real credentials
- Use strong `SECRET_KEY` in production
- Enable HTTPS for all endpoints
- Implement rate limiting for production
- Sanitize all user inputs
- Use environment-specific database credentials

## 📈 Monitoring

### Health Checks

```bash
# Basic health
curl http://localhost:8000/health

# Readiness (checks all dependencies)
curl http://localhost:8000/ready
```

### Metrics to Monitor

- Call volume and duration
- API response times
- Error rates
- Sentiment trends
- Database connection pool

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Twilio](https://www.twilio.com/) - Voice API
- [OpenAI](https://openai.com/) - Whisper and GPT-4
- [ElevenLabs](https://elevenlabs.io/) - Text-to-Speech
- [FastAPI](https://fastapi.tiangolo.com/) - Web Framework
- [PostgreSQL](https://www.postgresql.org/) - Database

---

**Built with ❤️ by Rafay - AI Engineer**

For questions or support, please open an issue on GitHub.
"# Ai_Calling_Agent" 
"# Ai_Calling_Agent" 
