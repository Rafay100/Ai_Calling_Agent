#!/bin/bash
# ===========================================
# AI Calling Agent - Setup Script
# ===========================================
# This script helps you set up the AI Calling Agent locally

set -e

echo "============================================"
echo "  AI Calling Agent - Setup Script"
echo "============================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv
echo "Virtual environment created"

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ".env file created. Please edit with your API keys!"
else
    echo ""
    echo ".env file already exists"
fi

# Check PostgreSQL
echo ""
echo "Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "PostgreSQL client found"
    echo "Make sure you have created the database:"
    echo "  createdb ai_calling_agent"
else
    echo "PostgreSQL client not found"
    echo "Please install PostgreSQL or use Docker"
fi

echo ""
echo "============================================"
echo "  Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Create PostgreSQL database: createdb ai_calling_agent"
echo "3. Start the application: uvicorn app.main:app --reload"
echo "4. Set up ngrok: ngrok http 8000"
echo "5. Configure Twilio webhook to: https://your-ngrok-url.ngrok.io/api/voice"
echo ""
