#!/bin/bash

# ContentBlitz Quick Start Script

echo "🚀 Starting ContentBlitz..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY"
    echo ""
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found!"
    echo "   Creating virtual environment..."
    python -m venv venv
    echo "   Installing dependencies..."
    source venv/bin/activate
    pip install -r requirements.txt
else
    echo "✅ Virtual environment found"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if OpenAI API key is set
if grep -q "OPENAI_API_KEY=sk-" .env; then
    echo "✅ OpenAI API key found"
else
    echo "⚠️  Warning: OpenAI API key not set in .env file"
    echo "   Please edit .env and add: OPENAI_API_KEY=sk-your-key-here"
    echo ""
fi

# Start the server
echo "🌐 Starting server on http://localhost:8000"
echo "📱 UI available at: http://localhost:8000/ui"
echo "📚 API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python main.py
