from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import os
import requests
import json
from dotenv import load_dotenv
from openai import OpenAI
import uvicorn

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Job Application Agent API",
    description="An API that analyzes job listings and recommends applications based on resume data",
    version="1.0.0"
)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
firecrawl_api_key = os.getenv("FIRECRAWL_API_KEY")

# Default jobs page URL
DEFAULT_JOBS_URL = "https://www.google.com/about/careers/applications/jobs/results"

# Pydantic models for request/response
class JobApplicationRequest(BaseModel):
    resume_data: str = Field(..., description="Resume content as text")
    jobs_page_url: Optional[str] = Field(default=DEFAULT_JOBS_URL, description="URL of the jobs page to scrape")

class JobRecommendation(BaseModel):
    job_title: str
    compensation: str
    apply_link: str

class JobApplicationResponse(BaseModel):
    success: bool
    message: str
    recommended_jobs: List[JobRecommendation]
    total_jobs_found: int

class ErrorResponse(BaseModel):
    success: bool = False
    error: str

# Helper functions from the original job_agent.py
def scrape_jobs_page(url: str) -> str:
    """Scrape the jobs page and return markdown content"""
    try:
        response = requests.post(
            "https://api.firecrawl.dev/v1/scrape",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {firecrawl_api_key}"
            },
            json={
                "url": url,
                "formats": ["markdown"]
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                return result['data']['markdown']
            else:
                raise Exception(f"Failed to scrape jobs page: {result.get('message', 'Unknown error')}")
        else:
            raise Exception(f"HTTP {response.status_code}: {response.text}")
    except requests.RequestException as e:
        raise Exception(f"Request error: {str(e)}")
    except json.JSONDecodeError as e:
        raise Exception(f"JSON decode error: {str(e)}")

def extract_apply_links(html_content: str) -> List[str]:
    """Extract job application links from scraped content using OpenAI"""
    prompt = f"""
    Extract up to 2 job application links from the given markdown content.
    Return the result as a JSON object with a single key 'apply_links' containing an array of strings (the links).
    The output should be a valid JSON object, with no additional text.
    Do not include any JSON markdown formatting or code block indicators.
    Provide only the raw JSON object as the response.

    Example of the expected format:
    {{"apply_links": ["https://example.com/job1", "https://example.com/job2", ...]}}

    Markdown content:
    {html_content[:100000]}
    """
    
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        if completion.choices:
            result = json.loads(completion.choices[0].message.content.strip())
            return result['apply_links']
        else:
            raise Exception("No apply links extracted")
    except json.JSONDecodeError as e:
        raise Exception(f"Error decoding JSON from OpenAI response: {str(e)}")
    except KeyError as e:
        raise Exception(f"Expected key not found in OpenAI response: {str(e)}")
    except Exception as e:
        raise Exception(f"Error during extraction: {str(e)}")

def extract_job_details(apply_links: List[str]) -> List[Dict[str, Any]]:
    """Extract detailed job information from each apply link"""
    extracted_data = []
    
    for index, link in enumerate(apply_links):
        try:
            response = requests.post(
                "https://api.firecrawl.dev/v1/scrape",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {firecrawl_api_key}"
                },
                json={
                    "url": link,
                    "formats": ["extract"],
                    "actions": [{
                        "type": "click",
                        "selector": "#job-overview"
                    }],
                    "extract": {
                        "schema": {
                            "type": "object",
                            "properties": {
                                "job_title": {"type": "string"},
                                "sub_division_of_organization": {"type": "string"},
                                "key_skills": {"type": "array", "items": {"type": "string"}},
                                "compensation": {"type": "string"},
                                "location": {"type": "string"},
                                "apply_link": {"type": "string"}
                            },
                            "required": ["job_title", "sub_division_of_organization", "key_skills", "compensation", "location", "apply_link"]
                        }
                    }
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    extracted_data.append(result['data']['extract'])
        except Exception as e:
            print(f"Error extracting job details for link {index}: {str(e)}")
            continue
    
    return extracted_data

def recommend_jobs(resume_data: str, job_listings: List[Dict[str, Any]]) -> List[JobRecommendation]:
    """Use OpenAI to recommend the best jobs based on resume"""
    prompt = f"""
    Please analyze the resume and job listings, and return a JSON list of the top 3 roles that best fit the candidate's experience and skills. Include only the job title, compensation, and apply link for each recommended role. The output should be a valid JSON array of objects in the following format, with no additional text:

    [
      {{
        "job_title": "Job Title",
        "compensation": "Compensation (if available, otherwise empty string)",
        "apply_link": "Application URL"
      }},
      ...
    ]

    Based on the following resume:
    {resume_data}

    And the following job listings:
    {json.dumps(job_listings, indent=2)}
    """

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        }
                    ]
                }
            ]
        )

        recommended_jobs_data = json.loads(completion.choices[0].message.content.strip())
        
        # Convert to JobRecommendation objects
        recommendations = []
        for job in recommended_jobs_data:
            recommendations.append(JobRecommendation(
                job_title=job.get("job_title", ""),
                compensation=job.get("compensation", ""),
                apply_link=job.get("apply_link", "")
            ))
        
        return recommendations
    except Exception as e:
        raise Exception(f"Error generating recommendations: {str(e)}")

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Job Application Agent API",
        "version": "1.0.0",
        "endpoints": {
            "POST /apply": "Submit resume and get job recommendations",
            "GET /health": "Health check endpoint"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}

@app.post("/apply", response_model=JobApplicationResponse)
async def process_job_application(request: JobApplicationRequest):
    """
    Process job application by analyzing resume and recommending jobs
    
    - **resume_data**: Resume content as text
    - **jobs_page_url**: URL of the jobs page to scrape (optional, defaults to Google Careers)
    """
    try:
        # Step 1: Scrape the jobs page
        html_content = scrape_jobs_page(request.jobs_page_url)
        
        # Step 2: Extract apply links
        apply_links = extract_apply_links(html_content)
        
        if not apply_links:
            return JobApplicationResponse(
                success=False,
                message="No job application links found on the page",
                recommended_jobs=[],
                total_jobs_found=0
            )
        
        # Step 3: Extract detailed job information
        job_listings = extract_job_details(apply_links)
        
        if not job_listings:
            return JobApplicationResponse(
                success=False,
                message="No job details could be extracted",
                recommended_jobs=[],
                total_jobs_found=len(apply_links)
            )
        
        # Step 4: Generate recommendations
        recommended_jobs = recommend_jobs(request.resume_data, job_listings)
        
        return JobApplicationResponse(
            success=True,
            message=f"Successfully processed {len(job_listings)} jobs and generated recommendations",
            recommended_jobs=recommended_jobs,
            total_jobs_found=len(job_listings)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing job application: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
