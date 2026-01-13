#!/bin/bash

# Exit on error
set -e

IMAGE_NAME="data-assistant"
PORT="8501"

echo "Building Docker image: $IMAGE_NAME"
docker build -t $IMAGE_NAME .

echo "Running Docker container on port $PORT"
docker run -p $PORT:$PORT \
    -e GEMINI_API_KEY="${GEMINI_API_KEY}" \
    $IMAGE_NAME