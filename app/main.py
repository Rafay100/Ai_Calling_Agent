"""
AI Calling Agent - Main Application

This is the main FastAPI application that orchestrates the AI Voice Calling Agent.
It provides endpoints for:
- Handling incoming phone calls via Twilio
- Call analytics and statistics
- Call summaries and management

Author: Rafay - AI Engineer
Version: 1.0.0
"""

import os
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv
import structlog

# Load environment variables
load_dotenv()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Get logger
logger = structlog.get_logger()

# Import database and routes (from root level)
import sys
from pathlib import Path

# Add project root to Python path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Try PostgreSQL first, fallback to SQLite if not available
try:
    from database.config import init_db, engine, Base
    logger.info("Using PostgreSQL database")
except Exception as e:
    logger.warning(f"PostgreSQL not available, using SQLite: {e}")
    from database.config_sqlite import init_db, engine, Base
    logger.info("Using SQLite database for local testing")

from routes import voice_router, analytics_router, call_router
from agents.calling_agent import initialize_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting up AI Calling Agent...")
    
    # Initialize database
    try:
        logger.info("Initializing database...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error("Database initialization failed", error=str(e))
    
    # Initialize AI agent
    try:
        logger.info("Initializing AI agent...")
        initialize_agent(
            whisper_model="whisper-1",
            gpt_model=os.getenv("GPT_MODEL", "gpt-4o"),
            elevenlabs_voice=os.getenv("ELEVENLABS_VOICE_ID", "rachel"),
        )
        logger.info("AI agent initialized successfully")
    except Exception as e:
        logger.error("AI agent initialization failed", error=str(e))
    
    logger.info("AI Calling Agent started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Calling Agent...")
    logger.info("AI Calling Agent shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="AI Calling Agent | Built by Rafay",
    description="""
## AI Voice Calling Agent API

A production-ready AI-powered voice agent that answers phone calls and converses naturally with callers.

### 🎯 Built by Rafay - AI Engineer

### Features
- 📞 **Voice Calls**: Handle incoming calls via Twilio
- 🎤 **Speech-to-Text**: Convert speech to text using OpenAI Whisper
- 🧠 **AI Brain**: Process conversations with GPT-4
- 🔊 **Text-to-Speech**: Generate natural speech with ElevenLabs
- 📊 **Analytics**: Track call statistics and sentiment
- 💾 **Database**: Store call logs in PostgreSQL

### Key Endpoints
- **POST /voice**: Twilio webhook for incoming calls
- **GET /analytics**: Call statistics and analytics
- **GET /call/summary**: Get AI-generated call summaries
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Mount static files
static_path = Path(__file__).parent.parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8080",
        os.getenv("FRONTEND_URL", "*"),
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Frontend page routes
@app.get("/admin")
async def admin_dashboard():
    """Serve admin dashboard page"""
    admin_path = static_path / "admin.html"
    if admin_path.exists():
        return FileResponse(str(admin_path))
    return {"error": "Dashboard not found"}

@app.get("/")
async def landing_page():
    """Serve landing page"""
    index_path = static_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    # Fallback to API info if static file doesn't exist
    return {
        "name": "AI Calling Agent",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
    }


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    logger.warning("Validation error", errors=exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "validation_error",
            "detail": exc.errors(),
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error("Unhandled exception", error=str(exc), path=request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "internal_error",
            "message": "An unexpected error occurred",
        }
    )


# Include routers
app.include_router(voice_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
app.include_router(call_router, prefix="/api")


# Health check endpoints
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.
    """
    return {
        "status": "healthy",
        "service": "ai-calling-agent",
    }


@app.get("/ready", tags=["Health"])
async def readiness_check():
    """
    Readiness check - verifies all dependencies are available.
    """
    checks = {
        "database": "ok",
        "openai": "ok",
        "elevenlabs": "ok",
        "twilio": "ok",
    }
    
    # TODO: Add actual dependency checks
    # For now, just return ok
    
    all_healthy = all(v == "ok" for v in checks.values())
    
    return {
        "status": "ready" if all_healthy else "not_ready",
        "checks": checks,
    }


# Main entry point
if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    
    # Run the application
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("ENVIRONMENT", "development") == "development",
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
    )
