#!/bin/bash
# Run SafeEats Full Stack Application

echo "🥗 SafeEats Full Stack Application"
echo "==================================="
echo ""

# Check dependencies
echo "Checking dependencies..."

if ! command -v uv &> /dev/null; then
    echo "❌ Error: uv is not installed"
    echo "Install with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    exit 1
fi

# Install dependencies
echo "📦 Installing backend dependencies..."
uv sync

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run the application:"
echo "  1. Backend:  ./start_backend.sh   (or: uv run uvicorn backend.main:app --reload)"
echo "  2. Frontend: ./start_frontend.sh  (or: cd frontend && python3 -m http.server 3000)"
echo ""
echo "Then open: http://localhost:3000"
echo ""
