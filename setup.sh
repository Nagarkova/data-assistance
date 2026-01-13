#!/bin/bash

# Setup script for Data Assistant

echo "==================================="
echo "Data Assistant Setup"
echo "==================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements_new.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your GOOGLE_API_KEY"
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p uploads csv_output

# Make scripts executable
echo ""
echo "Making scripts executable..."
chmod +x start_backend.sh start_frontend.sh

echo ""
echo "==================================="
echo "✅ Setup complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your GOOGLE_API_KEY"
echo "2. Run './start_backend.sh' in one terminal"
echo "3. Run './start_frontend.sh' in another terminal"
echo "4. Open http://localhost:7860 in your browser"
echo ""

