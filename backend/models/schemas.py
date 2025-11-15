"""
Pydantic schemas for request/response models
"""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime


class PDFUploadResponse(BaseModel):
    """Response after PDF upload and processing"""
    session_id: str
    topics: List[str]
    summary: str
    status: Literal["pdf_processed"]
    pages_processed: int
    extraction_timestamp: datetime


class ExamGenerationRequest(BaseModel):
    """Request to generate exam"""
    session_id: str
    difficulty: Literal["easy", "medium", "hard"]
    num_questions: Optional[int] = Field(default=10, ge=5, le=20)
    question_types: Optional[List[str]] = ["multiple_choice", "true_false", "short_answer"]


class Question(BaseModel):
    """Individual question model"""
    id: str
    question: str
    options: Optional[List[str]] = None  # For multiple choice
    question_type: Literal["multiple_choice", "true_false", "short_answer"]
    difficulty: Literal["easy", "medium", "hard"]
    topic: str
    correct_answer: str
    points: int = 1


class ExamGenerationResponse(BaseModel):
    """Response with generated exam"""
    exam_id: str
    session_id: str
    difficulty: Literal["easy", "medium", "hard"]
    questions: List[Question]
    total_points: int
    time_limit_minutes: int = 30


class Answer(BaseModel):
    """User's answer to a question"""
    question_id: str
    user_answer: str


class SubmitAnswersRequest(BaseModel):
    """Request to submit exam answers"""
    session_id: str
    exam_id: str
    answers: List[Answer]
    time_taken_minutes: Optional[float] = None


class QuestionEvaluation(BaseModel):
    """Evaluation of a single question"""
    question_id: str
    question: str
    user_answer: str
    correct_answer: str
    correct: bool
    explanation: str
    points_earned: int
    points_possible: int
    topic: str


class SubmitAnswersResponse(BaseModel):
    """Response after evaluating answers"""
    session_id: str
    exam_id: str
    score: float  # Percentage 0-100
    points_earned: int
    points_possible: int
    questions_evaluated: List[QuestionEvaluation]
    weak_topics: List[str]
    strong_topics: List[str]
    difficulty_recommendation: Literal["easier", "same", "harder"]
    feedback: str
    study_suggestions: Optional[List[str]] = None


class NextExamRequest(BaseModel):
    """Request for next exam recommendation"""
    session_id: str
    previous_score: float
    previous_difficulty: Literal["easy", "medium", "hard"]
    continue_learning: bool = True


class NextExamResponse(BaseModel):
    """Response with next exam recommendation"""
    next_difficulty: Literal["easy", "medium", "hard"]
    message: str
    recommended_action: str
    topics_to_focus: List[str]
    estimated_questions: int
    progress_summary: str


class Session(BaseModel):
    """Session model for tracking user progress"""
    session_id: str
    pdf_content: str
    topics: List[str]
    exam_history: List[dict] = []
    current_difficulty: Literal["easy", "medium", "hard"] = "easy"
    average_score: float = 0.0
    exams_completed: int = 0
    created_at: datetime
    last_activity: datetime


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: str
    status_code: int
    timestamp: datetime
