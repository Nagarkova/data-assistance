#!/bin/bash

# Start Data Assistant Application

echo "====================================="
echo "🚀 Data Assistant Startup"
echo "====================================="

cd "$(dirname "$0")"

# Check if backend is running
if ! curl -s http://localhost:8000/ > /dev/null 2>&1; then
    echo "⚠️  Backend is not running!"
    echo "Starting backend in background..."
    
    # Start backend
    PYTHONPATH=$(pwd) venv/bin/python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
    BACKEND_PID=$!
    echo "Backend PID: $BACKEND_PID"
    
    # Wait for backend to start
    echo "Waiting for backend to start..."
    for i in {1..10}; do
        if curl -s http://localhost:8000/ > /dev/null 2>&1; then
            echo "✅ Backend started successfully!"
            break
        fi
        sleep 1
    done
fi

# Start frontend
echo ""
echo "Starting frontend..."
PYTHONPATH=$(pwd) venv/bin/python frontend/app_main.py

# Cleanup on exit
trap "echo 'Stopping services...'; pkill -f 'uvicorn backend.main:app'" EXIT



