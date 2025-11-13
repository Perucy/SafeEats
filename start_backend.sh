#!/bin/bash
# Start SafeEats Backend Server

echo "🚀 Starting SafeEats Backend Server..."
echo "=================================="

# Check if uv is available
if ! command -v uv &> /dev/null; then
    echo "❌ Error: uv is not installed"
    echo "Please install uv: https://github.com/astral-sh/uv"
    exit 1
fi

# Sync dependencies
echo "📦 Installing dependencies..."
uv sync

# Start the backend server
echo "🌐 Starting FastAPI server on http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""
uv run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
