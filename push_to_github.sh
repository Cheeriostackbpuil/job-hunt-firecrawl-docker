#!/bin/bash

# Quick commit and push script
echo "📦 Committing and pushing changes to GitHub"
echo "=========================================="

# Add all files
echo "Adding files to git..."
git add .

# Check what will be committed
echo ""
echo "Files to be committed:"
git status --short

# Commit with a descriptive message
echo ""
echo "Committing changes..."
git commit -m "Add Docker setup, API integration, and environment configuration

- Added Dockerfile and docker-compose.yml for containerized deployment
- Created FastAPI application with job recommendation endpoints
- Integrated existing .env file with API keys
- Added proper .gitignore and .dockerignore files
- Created test scripts and documentation
- Set up health checks and security features"

# Push to GitHub
echo ""
echo "Pushing to GitHub..."
git push origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully pushed to GitHub!"
    echo "🌐 Repository: https://github.com/Cheeriostackbpuil/job-hunt-firecrawl-docker"
else
    echo ""
    echo "❌ Push failed. You may need to authenticate first."
    echo "Run: ./setup_github_auth.sh for authentication help"
fi
