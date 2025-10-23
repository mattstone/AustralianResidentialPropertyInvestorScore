#!/bin/bash

# MicroBurbs - Quick Start Script

echo "========================================"
echo "MicroBurbs Dashboard - Quick Start"
echo "========================================"
echo ""

# Check for Flask
if ! python3 -c "import flask" 2>/dev/null; then
    echo "⚠️  Flask not found. Installing dependencies..."
    pip3 install flask pandas numpy
    echo ""
fi

# Kill any existing process on port 8088
echo "🧹 Clearing port 8088..."
lsof -ti:8088 | xargs kill -9 2>/dev/null || true
sleep 1

# Start the server
echo "🚀 Starting MicroBurbs Dashboard..."
echo ""
python3 app.py

