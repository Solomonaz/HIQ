# Adaptive PDF-to-Exam Learning System

An AI-driven learning assistant that automatically extracts educational content from PDF files, generates exams, evaluates answers, and dynamically adjusts difficulty based on learner performance.

## Features

- ✨ PDF content extraction and analysis
- 📝 Automatic exam generation from PDF content
- 🎯 Adaptive difficulty adjustment based on performance
- 📊 Detailed answer evaluation with explanations
- 📚 Study guidance for weak topics
- 🔄 Continuous learning loop until proficiency is reached

## Tech Stack

- **Backend:** Python FastAPI
- **Frontend:** HTML/CSS/JavaScript (Vanilla JS for simplicity)
- **AI:** OpenAI GPT for content extraction and question generation
- **PDF Processing:** PyPDF2
- **Database:** In-memory session storage (Redis optional)

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js (optional, for development tools)
- OpenAI API key

### Installation

1. Clone the repository:
```bash
cd HIQ
```

2. Install backend dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Create .env file and add:
OPENAI_API_KEY=your_api_key_here
```

4. Run the application:
```bash
python main.py
```

5. Open browser at `http://localhost:8000`

## API Endpoints

- `POST /upload-pdf` - Upload and process PDF
- `POST /generate-exam` - Generate exam with specified difficulty
- `POST /submit-answers` - Submit and evaluate answers
- `POST /next-exam` - Get next exam recommendation

## Adaptive Logic

- **Score 80%+**: Move to harder difficulty
- **Score 50-79%**: Maintain current difficulty with targeted explanations
- **Score <50%**: Move to easier difficulty with study guidance

## Project Structure

```
HIQ/
├── backend/
│   ├── app.py           # FastAPI application
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   ├── models/          # Data models
│   └── utils/           # Utilities
├── frontend/
│   ├── index.html       # Main UI
│   ├── style.css        # Styling
│   └── script.js        # Frontend logic
├── tests/               # Test files
├── requirements.txt     # Python dependencies
└── .env                 # Environment variables
"# HIQ" 
