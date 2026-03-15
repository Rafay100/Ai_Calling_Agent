@echo off
REM ===========================================
REM AI Calling Agent - Quick Start Script
REM ===========================================

echo ============================================
echo   AI Calling Agent - Starting...
echo ============================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if dependencies are installed
echo Checking dependencies...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo Dependencies already installed
)
echo.

REM Check if .env file exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and add your API keys
    echo.
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo ============================================
    echo   IMPORTANT: Edit .env with your API keys!
    echo ============================================
    echo.
    echo Required keys:
    echo - OPENAI_API_KEY
    echo - ELEVENLABS_API_KEY
    echo - TWILIO_ACCOUNT_SID
    echo - TWILIO_AUTH_TOKEN
    echo - TWILIO_PHONE_NUMBER
    echo - DATABASE_URL
    echo.
    pause
)

REM Check database connection
echo Checking database connection...
python -c "from database.config import engine; print('Database config OK')" 2>nul
if errorlevel 1 (
    echo.
    echo ============================================
    echo   DATABASE ERROR!
    echo ============================================
    echo.
    echo Please ensure PostgreSQL is running and DATABASE_URL is correct in .env
    echo.
    echo To create the database:
    echo   createdb ai_calling_agent
    echo.
    echo Or using psql:
    echo   psql -U postgres -c "CREATE DATABASE ai_calling_agent;"
    echo.
    pause
    goto :end
)
echo Database connection OK
echo.

REM Start the application
echo ============================================
echo   Starting AI Calling Agent...
echo ============================================
echo.
echo API will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo Health Check: http://localhost:8000/health
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

:end
