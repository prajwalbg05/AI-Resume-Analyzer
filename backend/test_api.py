import os
import sys
import time
import subprocess
import requests
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_dummy_pdf(filename, text_content):
    """
    Creates a simple PDF file with the given text content using reportlab.
    """
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont("Helvetica", 10)
    y = 750
    for line in text_content.split('\n'):
        c.drawString(72, y, line)
        y -= 15
    c.save()

def main():
    print("--- Starting Backend API Test ---")
    
    # Define files and mock data
    pdf_filename = "test_resume.pdf"
    resume_text = "John Doe\nSoftware Engineer with 5 years of experience in Python, React, and SQL. BS in Computer Science."
    job_desc = "We are looking for a Software Engineer with 5+ years of experience. Must know Python, React, AWS, Docker, and SQL. BS degree required."
    
    print("Creating dummy PDF resume...")
    create_dummy_pdf(pdf_filename, resume_text)
    
    # Start FastAPI server in the background
    print("Starting FastAPI server...")
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", "8000", "--host", "127.0.0.1"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to boot
    time.sleep(3)
    
    try:
        # Check health endpoint
        print("Checking health endpoint...")
        health_resp = requests.get("http://127.0.0.1:8000/api/health")
        print(f"Health check status: {health_resp.status_code}")
        print(f"Health check response: {health_resp.json()}")
        
        # Test analysis endpoint
        print("Sending upload & analysis request...")
        with open(pdf_filename, "rb") as f:
            files = {"file": (pdf_filename, f, "application/pdf")}
            data = {"job_description": job_desc}
            
            response = requests.post("http://127.0.0.1:8000/api/analyze", files=files, data=data)
            
        print(f"Analysis status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("\nAnalysis SUCCESS! Received JSON keys:")
            print(list(result.keys()))
            print(f"\nOverall Score: {result['overall_score']}")
            print(f"Skills Score: {result['skills_score']}")
            print(f"Matched Skills: {result['matched_skills']}")
            print(f"Missing Skills: {result['missing_skills']}")
            print(f"Experience details: {result['detected_experience']}")
            print(f"Education details: {result['detected_education']}")
            print(f"Mock data used: {result.get('mock_data_used')}")
        else:
            print(f"Error details: {response.text}")
            
    except Exception as e:
        print(f"Test failed with error: {str(e)}")
        
    finally:
        # Clean up
        print("Stopping FastAPI server...")
        server_process.terminate()
        server_process.wait()
        
        if os.path.exists(pdf_filename):
            os.remove(pdf_filename)
            print("Removed temporary test PDF.")
            
    print("--- Test Completed ---")

if __name__ == "__main__":
    main()
