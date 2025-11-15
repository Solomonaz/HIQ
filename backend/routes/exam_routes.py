"""
Exam generation and evaluation routes
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
import uuid
from datetime import datetime

from ..services.ai_service import AIService
from ..models.schemas import (
    ExamGenerationRequest, ExamGenerationResponse,
    SubmitAnswersRequest, SubmitAnswersResponse,
    NextExamRequest, NextExamResponse,
    Question, QuestionEvaluation
)
from ..utils.session_manager import SessionManager

router = APIRouter(prefix="/api", tags=["exam"])

# Initialize services
ai_service = AIService()
session_manager = SessionManager()


@router.post("/generate-exam", response_model=ExamGenerationResponse)
async def generate_exam(request: ExamGenerationRequest) -> ExamGenerationResponse:
    """
    Generate an exam based on extracted content
    """
    try:
        # Get session
        session = await session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get content and topics (note: the key is "pdf_content" not "content")
        content = session.get("pdf_content", "")
        topics = session.get("topics", [])
        
        if not content:
            raise HTTPException(status_code=400, detail="No content found in session")
        
        # Generate exam questions
        questions_data = ai_service.generate_exam(
            content=content,
            topics=topics,
            difficulty=request.difficulty,
            num_questions=request.num_questions or 10
        )
        
        # Convert to Question models
        questions = []
        total_points = 0
        
        for q_data in questions_data:
            if q_data:  # Skip None questions
                question = Question(**q_data)
                questions.append(question)
                total_points += question.points
        
        # Create exam ID
        exam_id = str(uuid.uuid4())
        
        # Store current exam in session
        exam_data = {
            "exam_id": exam_id,
            "session_id": request.session_id,
            "difficulty": request.difficulty,
            "questions": questions_data,
            "total_points": total_points,
            "created_at": datetime.now()
        }
        
        await session_manager.store_current_exam(request.session_id, exam_data)
        
        # Determine time limit based on difficulty
        time_limits = {"easy": 20, "medium": 30, "hard": 40}
        time_limit = time_limits.get(request.difficulty, 30)
        
        return ExamGenerationResponse(
            exam_id=exam_id,
            session_id=request.session_id,
            difficulty=request.difficulty,
            questions=questions,
            total_points=total_points,
            time_limit_minutes=time_limit
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/submit-answers", response_model=SubmitAnswersResponse)
async def submit_answers(request: SubmitAnswersRequest) -> SubmitAnswersResponse:
    """
    Evaluate exam answers
    """
    try:
        # Get session
        session = await session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get current exam
        exam_data = await session_manager.get_current_exam(request.session_id, request.exam_id)
        if not exam_data:
            raise HTTPException(status_code=404, detail="Exam not found")
        
        # Get questions from exam
        questions = exam_data.get("questions", [])
        if not questions:
            raise HTTPException(status_code=400, detail="No questions found in exam")
        
        # Evaluate answers
        evaluation_result = ai_service.evaluate_answers(
            questions=questions,
            answers=[answer.dict() for answer in request.answers]
        )
        
        # Convert evaluations to QuestionEvaluation models
        questions_evaluated = []
        for eval_data in evaluation_result["questions_evaluated"]:
            question_eval = QuestionEvaluation(**eval_data)
            questions_evaluated.append(question_eval)
        
        # Prepare exam history entry
        exam_history_entry = {
            "exam_id": request.exam_id,
            "difficulty": exam_data["difficulty"],
            "score": evaluation_result["score"],
            "points_earned": evaluation_result["points_earned"],
            "points_possible": evaluation_result["points_possible"],
            "time_taken_minutes": request.time_taken_minutes,
            "completed_at": datetime.now(),
            "next_difficulty": evaluation_result["difficulty_recommendation"]
        }
        
        # Add to exam history
        await session_manager.add_exam_to_history(request.session_id, exam_history_entry)
        
        return SubmitAnswersResponse(
            session_id=request.session_id,
            exam_id=request.exam_id,
            score=evaluation_result["score"],
            points_earned=evaluation_result["points_earned"],
            points_possible=evaluation_result["points_possible"],
            questions_evaluated=questions_evaluated,
            weak_topics=evaluation_result["weak_topics"],
            strong_topics=evaluation_result["strong_topics"],
            difficulty_recommendation=evaluation_result["difficulty_recommendation"],
            feedback=evaluation_result["feedback"],
            study_suggestions=evaluation_result.get("study_suggestions")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/next-exam", response_model=NextExamResponse)
async def get_next_exam_recommendation(request: NextExamRequest) -> NextExamResponse:
    """
    Get recommendation for next exam
    """
    try:
        # Get session
        session = await session_manager.get_session(request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get exam history
        exam_history = session.get("exam_history", [])
        
        # Get recommendation from AI service
        recommendation = ai_service.get_next_exam_recommendation(
            score=request.previous_score,
            current_difficulty=request.previous_difficulty,
            exam_history=exam_history
        )
        
        # Get topics to focus on from recent weak performance
        topics_to_focus = []
        if exam_history:
            # Get weak topics from last few exams
            recent_exams = exam_history[-3:]
            for exam in recent_exams:
                weak_topics = exam.get("weak_topics", [])
                topics_to_focus.extend(weak_topics)
            
            # Remove duplicates
            topics_to_focus = list(set(topics_to_focus))
        
        recommendation["topics_to_focus"] = topics_to_focus[:5]
        
        return NextExamResponse(**recommendation)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
