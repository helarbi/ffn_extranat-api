#!/bin/bash
# Start the FastAPI server

set -e

if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)' 2>/dev/null; then
    echo "Error: Python 3.8 or newer is required."
    exit 1
fi

# Check if virtual environment exists and points to this project
VENV_PREFIX="$(./venv/bin/python -c 'import sys; print(sys.prefix)' 2>/dev/null || true)"
VENV_CONFIG="$(grep '^command = ' venv/pyvenv.cfg 2>/dev/null || true)"
if [ ! -f "venv/pyvenv.cfg" ] ||
   [ "$VENV_PREFIX" != "$PWD/venv" ] ||
   [[ "$VENV_CONFIG" != *"$PWD/venv"* ]]; then
    if [ -d "venv" ]; then
        echo "Existing virtual environment is invalid; recreating it..."
        rm -rf venv
    fi
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Ensure pip is available in the virtual environment
if ! python -m pip --version >/dev/null 2>&1; then
    echo "Installing pip in the virtual environment..."
    python -m ensurepip --upgrade
fi

# Install dependencies
echo "Installing dependencies..."
python -m pip install -r requirements.txt

# Start the server
echo "Starting FastAPI server..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
