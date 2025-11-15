"""
Test the complete exam generation flow with proper PDF
"""
import requests
import json
import time

# Base URL
BASE_URL = "http://localhost:8000/api"

def test_complete_flow():
    print("🚀 Testing Complete Exam Generation Flow")
    print("=" * 50)
    
    # Step 1: Upload PDF
    print("\n📄 Step 1: Uploading PDF with actual content...")
    with open("test_content.pdf", "rb") as f:
        files = {"file": ("test_content.pdf", f, "application/pdf")}
        response = requests.post(f"{BASE_URL}/upload-pdf", files=files)
    
    if response.status_code != 200:
        print(f"❌ Error uploading PDF: {response.text}")
        return
    
    upload_result = response.json()
    session_id = upload_result["session_id"]
    print(f"✅ PDF uploaded successfully!")
    print(f"   Session ID: {session_id}")
    print(f"   Topics found: {upload_result['topics'][:5] if upload_result['topics'] else 'None'}")
    print(f"   Summary: {upload_result['summary'][:200]}...")
    
    # Step 2: Generate exam
    print("\n📝 Step 2: Generating exam questions...")
    exam_request = {
        "session_id": session_id,
        "difficulty": "medium",
        "num_questions": 10  # Valid number >= 5
    }
    
    response = requests.post(
        f"{BASE_URL}/generate-exam",
        json=exam_request
    )
    
    if response.status_code != 200:
        print(f"❌ Error generating exam: Status {response.status_code}")
        print(f"   Response: {response.text}")
        return
    
    exam_result = response.json()
    exam_id = exam_result["exam_id"]
    questions = exam_result["questions"]
    
    print(f"✅ Exam generated successfully!")
    print(f"   Exam ID: {exam_id}")
    print(f"   Number of questions: {len(questions)}")
    print(f"   Total points: {exam_result['total_points']}")
    print(f"   Time limit: {exam_result.get('time_limit_minutes', 'N/A')} minutes")
    
    # Display sample questions
    print("\n📋 Sample Questions:")
    for i, q in enumerate(questions[:3], 1):  # Show first 3 questions
        print(f"\n   Question {i}:")
        print(f"   Type: {q['question_type']}")
        print(f"   Difficulty: {q['difficulty']}")
        print(f"   Points: {q['points']}")
        print(f"   Question: {q['question'][:100]}...")
        
        if q['question_type'] in ['multiple_choice', 'true_false'] and q.get('options'):
            print(f"   Options: {len(q['options'])} choices available")
        
        print(f"   Topic: {q.get('topic', 'N/A')}")
    
    # Step 3: Submit sample answers
    print("\n🎯 Step 3: Submitting sample answers...")
    
    # Create sample answers
    answers = []
    for q in questions:
        if q['question_type'] == 'multiple_choice' and q.get('options'):
            # Pick first option for multiple choice
            answer = q['options'][0]
        elif q['question_type'] == 'true_false':
            answer = "True"
        else:  # short_answer
            answer = "This is a sample answer for testing purposes"
        
        answers.append({
            "question_id": q['id'],
            "user_answer": answer
        })
    
    submit_request = {
        "session_id": session_id,
        "exam_id": exam_id,
        "answers": answers,
        "time_taken_minutes": 15
    }
    
    response = requests.post(
        f"{BASE_URL}/submit-answers",
        json=submit_request
    )
    
    if response.status_code != 200:
        print(f"❌ Error submitting answers: {response.text}")
        return
    
    evaluation = response.json()
    print(f"✅ Answers evaluated successfully!")
    print(f"   Score: {evaluation['score']}%")
    print(f"   Points earned: {evaluation['points_earned']}/{evaluation['points_possible']}")
    print(f"   Weak topics: {evaluation.get('weak_topics', [])}")
    print(f"   Strong topics: {evaluation.get('strong_topics', [])}")
    print(f"   Feedback: {evaluation.get('feedback', 'N/A')}")
    
    print("\n" + "=" * 50)
    print("✅ All tests completed successfully!")
    print("🎉 The exam generation system is working properly!")

if __name__ == "__main__":
    try:
        test_complete_flow()
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
