"""
Test script for exam generation functionality
"""
import requests
import json
import time

# Base URL
BASE_URL = "http://localhost:8000/api"

def test_exam_generation():
    print("Testing Exam Generation...")
    
    # Step 1: Upload a PDF
    print("\n1. Uploading PDF...")
    with open("minimal_test.pdf", "rb") as f:
        files = {"file": ("minimal_test.pdf", f, "application/pdf")}
        response = requests.post(f"{BASE_URL}/upload-pdf", files=files)
    
    if response.status_code != 200:
        print(f"Error uploading PDF: {response.text}")
        return
    
    upload_result = response.json()
    session_id = upload_result["session_id"]
    print(f"PDF uploaded successfully! Session ID: {session_id}")
    print(f"Topics found: {upload_result['topics']}")
    
    # Wait a moment
    time.sleep(1)
    
    # Step 2: Generate exam
    print("\n2. Generating exam...")
    exam_request = {
        "session_id": session_id,
        "difficulty": "medium",
        "num_questions": 5
    }
    
    response = requests.post(
        f"{BASE_URL}/generate-exam",
        json=exam_request
    )
    
    if response.status_code != 200:
        print(f"Error generating exam: Status {response.status_code}")
        print(f"Response: {response.text}")
        return
    
    exam_result = response.json()
    exam_id = exam_result["exam_id"]
    questions = exam_result["questions"]
    
    print(f"Exam generated successfully! Exam ID: {exam_id}")
    print(f"Number of questions: {len(questions)}")
    print(f"Total points: {exam_result['total_points']}")
    
    # Display questions
    print("\n3. Exam Questions:")
    for i, q in enumerate(questions, 1):
        print(f"\n--- Question {i} ---")
        print(f"Type: {q['question_type']}")
        print(f"Difficulty: {q['difficulty']}")
        print(f"Points: {q['points']}")
        print(f"Question: {q['question']}")
        
        if q['question_type'] in ['multiple_choice', 'true_false']:
            print("Options:")
            for j, option in enumerate(q.get('options', []), 1):
                print(f"  {j}. {option[:100]}...")  # Truncate long options
        
        print(f"Topic: {q.get('topic', 'N/A')}")
    
    print("\n✅ Exam generation test completed successfully!")
    return session_id, exam_id

if __name__ == "__main__":
    try:
        test_exam_generation()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
