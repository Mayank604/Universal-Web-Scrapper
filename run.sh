#!/bin/bash

set -e

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install playwright browsers
python -m playwright install --with-deps

# Start server on :8000
uvicorn backend.main:app --host 0.0.0.0 --port 8000
