#!/bin/bash

# Start the Gradio frontend

echo "Starting Gradio frontend on port 7860..."

cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the frontend
python frontend/app_gradio.py

