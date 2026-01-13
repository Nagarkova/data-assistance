#!/bin/bash

# Start both backend and frontend services

cd "$(dirname "$0")"

echo "====================================="
echo "🚀 Data Assistant"
echo "====================================="

# Check if backend is already running
if curl -s http://localhost:8000/ > /dev/null 2>&1; then
    echo "✅ Backend is already running"
else
    echo "Starting Backend..."
    PYTHONPATH=$(pwd) venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
    BACKEND_PID=$!
    echo "Backend PID: $BACKEND_PID"
    
    # Wait for backend
    for i in {1..15}; do
        if curl -s http://localhost:8000/ > /dev/null 2>&1; then
            echo "✅ Backend started!"
            break
        fi
        sleep 1
    done
fi

echo ""
echo "Starting Frontend..."
echo "📍 Open http://localhost:7860 in your browser"
echo ""

# Start frontend (keeps running in foreground)
PYTHONPATH=$(pwd) venv/bin/python frontend/app_main.py



