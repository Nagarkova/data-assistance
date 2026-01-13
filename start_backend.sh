#!/bin/bash

# Start the FastAPI backend server

echo "Starting FastAPI backend on port 8000..."

cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the backend
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

