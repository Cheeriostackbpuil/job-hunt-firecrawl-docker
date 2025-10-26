# Job Application Agent API

A FastAPI application that analyzes job listings and recommends applications based on resume data.

## Features

- Scrapes job listings from any jobs page (defaults to Google Careers)
- Extracts job application links using AI
- Analyzes job details and requirements
- Recommends top 2 jobs based on resume match
- RESTful API with proper error handling
- Dockerized for easy deployment

## Setup

### Option 1: Docker (Recommended)

1. Your `.env` file is already configured with API keys ✅

2. Build and run with Docker Compose:
```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### Option 2: Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Your `.env` file is already configured with API keys ✅

3. Run the API:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Docker Commands

```bash
# Build the image
docker build -t job-recommend-api .

# Run the container
docker run -p 8000:8000 --env-file .env job-recommend-api

# Run with docker-compose
docker-compose up --build

# Run in background
docker-compose up -d

# Stop the services
docker-compose down

# View logs
docker-compose logs -f
```

## API Endpoints

### POST /apply
Submit resume data and get job recommendations.

**Request Body:**
```json
{
  "resume_data": "Your resume content as text...",
  "jobs_page_url": "https://example.com/jobs" // optional, defaults to Google Careers
}
```

**Response:**
```json
{
  "success": true,
  "message": "Successfully processed 3 jobs and generated recommendations",
  "recommended_jobs": [
    {
      "job_title": "Software Engineer",
      "compensation": "$80,000 - $120,000",
      "apply_link": "https://example.com/apply/123"
    }
  ],
  "total_jobs_found": 3
}
```

### GET /
Root endpoint with API information.

### GET /health
Health check endpoint.

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Example Usage

```bash
curl -X POST "http://localhost:8000/apply" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_data": "Your resume content here...",
    "jobs_page_url": "https://www.google.com/about/careers/applications/jobs/results"
  }'
```
