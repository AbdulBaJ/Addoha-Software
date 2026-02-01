#!/bin/bash

# Define project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"

# Navigate to project directory
cd "$PROJECT_DIR"

# Check if virtual environment exists
if [ -d "$VENV_DIR" ]; then
    echo "Activating virtual environment..."
    source "$VENV_DIR/bin/activate"
else
    echo "Virtual environment not found at $VENV_DIR"
    echo "Please set up the environment first."
    exit 1
fi

# Run the application
echo "Starting Chicken Traceability System..."
python app.py
