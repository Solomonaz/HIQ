"""
Main FastAPI application
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
import uvicorn
import os
from pathlib import Path

from .routes import pdf_routes, exam_routes
from .utils.session_manager import SessionManager

# Create FastAPI app
app = FastAPI(
    title="Adaptive PDF-to-Exam Learning System",
    description="AI-driven learning assistant that generates exams from PDFs",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers FIRST (before static files)
app.include_router(pdf_routes.router)
app.include_router(exam_routes.router)

# Root endpoint - serve the main HTML file
@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the frontend"""
    frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_path.exists():
        with open(frontend_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Welcome to Adaptive PDF-to-Exam Learning System API</h1>"

# Mount static files for CSS, JS, and other assets
static_path = Path(__file__).parent.parent / "frontend"
if static_path.exists():
    # Mount static files for specific file types
    @app.get("/{filename:path}")
    async def serve_static(filename: str):
        """Serve static files (CSS, JS, etc.)"""
        file_path = static_path / filename
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return {"error": "File not found"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("Starting Adaptive PDF-to-Exam Learning System...")
    print("API docs available at: http://localhost:8000/docs")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("Shutting down...")

# Exception handler for better error messages
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return {
        "error": "Internal server error",
        "detail": str(exc),
        "path": request.url.path
    }

if __name__ == "__main__":
    # Run the application
    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
