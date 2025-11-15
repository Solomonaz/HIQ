"""
PDF upload and processing routes
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict, Any
import uuid
from datetime import datetime

from ..services.pdf_processor import PDFProcessor
from ..services.ai_service import AIService
from ..models.schemas import PDFUploadResponse
from ..utils.session_manager import SessionManager

router = APIRouter(prefix="/api", tags=["pdf"])

# Initialize services
pdf_processor = PDFProcessor()
ai_service = AIService()
session_manager = SessionManager()


@router.post("/upload-pdf", response_model=PDFUploadResponse)
async def upload_pdf(file: UploadFile = File(...)) -> PDFUploadResponse:
    """
    Upload and process a PDF file
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be a PDF")
        
        # Read file content
        content = await file.read()
        
        # Process PDF
        result = pdf_processor.extract_text_from_pdf(content)
        
        if result["status"] != "success":
            raise HTTPException(status_code=400, detail=f"PDF processing failed: {result.get('error_message', 'Unknown error')}")
        
        # Extract text and sections
        text = result["text"]
        sections = pdf_processor.extract_sections(text)
        topics = pdf_processor.identify_topics(text, sections)
        summary = pdf_processor.create_summary(text)
        
        # Analyze content with AI
        ai_analysis = ai_service.analyze_content(text, topics)
        
        # Create session
        session_id = str(uuid.uuid4())
        session_data = {
            "session_id": session_id,
            "pdf_content": text,
            "topics": topics,
            "sections": sections,
            "ai_analysis": ai_analysis,
            "exam_history": [],
            "current_difficulty": "easy",
            "average_score": 0.0,
            "exams_completed": 0,
            "created_at": datetime.now(),
            "last_activity": datetime.now()
        }
        
        # Store session
        await session_manager.create_session(session_id, session_data)
        
        return PDFUploadResponse(
            session_id=session_id,
            topics=topics,
            summary=summary,
            status="pdf_processed",
            pages_processed=result["metadata"]["num_pages"],
            extraction_timestamp=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
