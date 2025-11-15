"""
Session management utility for storing user sessions
"""
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import json

class SessionManager:
    """
    Simple in-memory session manager for MVP
    In production, this would use Redis or a database
    """
    
    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}
        self._session_timeout = timedelta(hours=24)  # Sessions expire after 24 hours
    
    async def create_session(self, session_id: str, session_data: Dict[str, Any]) -> None:
        """Create a new session"""
        self._sessions[session_id] = session_data
        self._cleanup_expired_sessions()
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data by ID"""
        self._cleanup_expired_sessions()
        
        if session_id in self._sessions:
            # Update last activity
            self._sessions[session_id]["last_activity"] = datetime.now()
            return self._sessions[session_id]
        return None
    
    async def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """Update session data"""
        if session_id in self._sessions:
            self._sessions[session_id].update(updates)
            self._sessions[session_id]["last_activity"] = datetime.now()
            return True
        return False
    
    async def add_exam_to_history(self, session_id: str, exam_data: Dict[str, Any]) -> bool:
        """Add exam result to session history"""
        session = await self.get_session(session_id)
        if session:
            session["exam_history"].append(exam_data)
            session["exams_completed"] += 1
            
            # Update average score
            scores = [exam.get("score", 0) for exam in session["exam_history"]]
            session["average_score"] = sum(scores) / len(scores) if scores else 0
            
            # Update current difficulty
            session["current_difficulty"] = exam_data.get("next_difficulty", session["current_difficulty"])
            
            return await self.update_session(session_id, session)
        return False
    
    async def get_current_exam(self, session_id: str, exam_id: str) -> Optional[Dict[str, Any]]:
        """Get current exam data from session"""
        session = await self.get_session(session_id)
        if session and "current_exam" in session:
            if session["current_exam"].get("exam_id") == exam_id:
                return session["current_exam"]
        return None
    
    async def store_current_exam(self, session_id: str, exam_data: Dict[str, Any]) -> bool:
        """Store current exam in session"""
        return await self.update_session(session_id, {"current_exam": exam_data})
    
    def _cleanup_expired_sessions(self) -> None:
        """Remove expired sessions"""
        current_time = datetime.now()
        expired_sessions = []
        
        for session_id, session_data in self._sessions.items():
            last_activity = session_data.get("last_activity", session_data.get("created_at"))
            if isinstance(last_activity, datetime):
                if current_time - last_activity > self._session_timeout:
                    expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del self._sessions[session_id]
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete a session"""
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False
    
    async def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Get all active sessions (for debugging/admin)"""
        self._cleanup_expired_sessions()
        return self._sessions.copy()
