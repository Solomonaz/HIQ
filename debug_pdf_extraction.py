"""
Debug script to check PDF extraction and session storage
"""
import requests
import json
from backend.services.pdf_processor import PDFProcessor

def test_pdf_extraction():
    print("=== Testing PDF Extraction Directly ===")
    
    # Test 1: Direct PDF processing
    processor = PDFProcessor()
    with open("minimal_test.pdf", "rb") as f:
        pdf_content = f.read()
        result = processor.extract_text_from_pdf(pdf_content)
        
    print(f"Extraction status: {result['status']}")
    print(f"Text length: {len(result.get('text', ''))}")
    print(f"First 500 chars of text: {result.get('text', '')[:500]}")
    
    if result['status'] == 'error':
        print(f"Error: {result.get('error_message')}")
    
    # Test 2: API Upload
    print("\n=== Testing API Upload ===")
    BASE_URL = "http://localhost:8000/api"
    
    with open("minimal_test.pdf", "rb") as f:
        files = {"file": ("minimal_test.pdf", f, "application/pdf")}
        response = requests.post(f"{BASE_URL}/upload-pdf", files=files)
    
    print(f"Upload status code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        session_id = data.get("session_id")
        print(f"Session ID: {session_id}")
        print(f"Topics: {data.get('topics', [])}")
        print(f"Summary: {data.get('summary', '')[:200]}...")
        
        # Test 3: Check session contents
        print("\n=== Checking Session Contents ===")
        # We can't directly access the session from here, but we can try to generate an exam
        exam_request = {
            "session_id": session_id,
            "difficulty": "easy",
            "num_questions": 1
        }
        
        response = requests.post(f"{BASE_URL}/generate-exam", json=exam_request)
        print(f"Exam generation status: {response.status_code}")
        if response.status_code != 200:
            print(f"Error: {response.text}")
        else:
            print("✅ Exam generated successfully!")
    else:
        print(f"Upload error: {response.text}")

if __name__ == "__main__":
    test_pdf_extraction()
