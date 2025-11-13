#!/bin/bash
# Start SafeEats Frontend Server

echo "🎨 Starting SafeEats Frontend..."
echo "================================"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    exit 1
fi

# Start simple HTTP server
echo "🌐 Starting frontend server on http://localhost:3000"
echo "📱 Open your browser to: http://localhost:3000"
echo ""
cd frontend && python3 -m http.server 3000
