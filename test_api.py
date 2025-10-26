import requests
import json

# API endpoint
url = "http://localhost:8000/apply"

# Sample resume data
resume_data = """
Junyi Chen
Teacher & Paramedic
Vancouver, British Columbia, Canada

Summary
Experience

Music Teacher at Burnaby and Surrey School District
September 2022 - Present (2 years)
Burnaby, British Columbia, Canada
- Taught band and general music practices to students aged 5 to 18
- Developed and implemented lesson plans and curriculum
- Provided individual and group instruction
- Maintained student records and progress reports
- Collaborated with other teachers and staff to ensure a cohesive learning environment
- Participated in professional development opportunities to stay current with best practices in music education

Paramedic at BC Ambulance Service
Aug 2024 - Present (1 year 3 months)
Vancouver, British Columbia, Canada
- Provided emergency medical care to patients in a variety of settings
- Administered medications and treatments
- Transported patients to and from medical facilities with patient level of care
- Maintained patient records and progress reports
- Collaborated with other healthcare professionals to ensure a cohesive patient care experience
- Participated in professional development opportunities to stay current with best practices in emergency medical care

Education
University of British Columbia
Bachelor of Education

McGill University
Bachelor of Music, Piano Performance
"""

# Optional: use default Google Careers URL
jobs_page_url = "https://www.google.com/about/careers/applications/jobs/results"

# Prepare the request payload
payload = {
    "resume_data": resume_data,
    "jobs_page_url": jobs_page_url  # Can be omitted to use default
}

# Make the API request
try:
    print("Sending request to API...")
    response = requests.post(url, json=payload)
    
    # Check if request was successful
    if response.status_code == 200:
        result = response.json()
        print("\n✅ Success!")
        print(f"Message: {result.get('message')}")
        print(f"Total jobs found: {result.get('total_jobs_found')}")
        print("\nRecommended Jobs:")
        print("=" * 50)
        
        # Only show the first job
        recommended_jobs = result.get('recommended_jobs', [])
        if recommended_jobs:
            job = recommended_jobs[0]  # Get only the first job
            print(f"\nJob Title: {job.get('job_title')}")
            print(f"Compensation: {job.get('compensation')}")
            print(f"Apply Link: {job.get('apply_link')}")
            print("-" * 50)
        else:
            print("\nNo jobs recommended.")
            print("-" * 50)
    else:
        print(f"\n❌ Error: {response.status_code}")
        print(response.text)
        
except requests.exceptions.ConnectionError:
    print("❌ Error: Could not connect to API. Make sure the server is running.")
    print("Start the server with: python main.py")
except Exception as e:
    print(f"❌ Error: {str(e)}")
