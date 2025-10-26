#!/bin/bash

# Docker setup test script for Job Recommendation API

echo "🐳 Testing Docker setup for Job Recommendation API"
echo "=================================================="

# Check if .env file exists
if [ -f ".env" ]; then
    echo "✅ .env file found"
    echo "   - OPENAI_API_KEY: $(grep OPENAI_API_KEY .env | cut -d'=' -f2 | cut -c1-10)..."
    echo "   - FIRECRAWL_API_KEY: $(grep FIRECRAWL_API_KEY .env | cut -d'=' -f2 | cut -c1-10)..."
else
    echo "❌ .env file not found"
    echo "   Please create .env file with your API keys"
    exit 1
fi

echo ""
echo "🔧 Building Docker image..."
docker-compose build

if [ $? -eq 0 ]; then
    echo "✅ Docker image built successfully"
else
    echo "❌ Docker build failed"
    exit 1
fi

echo ""
echo "🚀 Starting the API..."
echo "   The API will be available at: http://localhost:8000"
echo "   API docs will be at: http://localhost:8000/docs"
echo ""
echo "   Press Ctrl+C to stop the service"
echo ""

docker-compose up
