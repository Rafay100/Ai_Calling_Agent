@echo off
REM ===========================================
REM AI Calling Agent - Setup Script (Windows)
REM ===========================================
REM This script helps you set up the AI Calling Agent locally

echo ============================================
echo   AI Calling Agent - Setup Script
echo ============================================
echo.

REM Check Python version
echo Checking Python version...
python --version
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
echo Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    echo.
    echo Creating .env file from template...
    copy .env.example .env
    echo .env file created. Please edit with your API keys!
) else (
    echo.
    echo .env file already exists
)

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo Next steps:
echo 1. Edit .env file with your API keys
echo 2. Create PostgreSQL database: createdb ai_calling_agent
echo 3. Start the application: uvicorn app.main:app --reload
echo 4. Set up ngrok: ngrok http 8000
echo 5. Configure Twilio webhook to: https://your-ngrok-url.ngrok.io/api/voice
echo.
pause
