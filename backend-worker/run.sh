#!/bin/bash
# Simple script to run the MintMine backend service

echo "🚀 Starting MintMine Shopify Scraper..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Run the service
echo "📡 Server running at: http://localhost:8000"
echo "📚 API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python -m uvicorn app.main:app --reload --port 8000
