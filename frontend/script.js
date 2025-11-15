// Adaptive PDF-to-Exam Learning System - Frontend JavaScript

// Global state
let state = {
    sessionId: null,
    currentExam: null,
    currentQuestionIndex: 0,
    answers: {},
    timer: null,
    timeRemaining: 0
};

// API Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// API Functions
async function uploadPDF(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        showLoading('Processing PDF...');
        const response = await fetch(`${API_BASE_URL}/upload-pdf`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) throw new Error('Upload failed');
        
        const data = await response.json();
        state.sessionId = data.session_id;
        
        hideLoading();
        return data;
    } catch (error) {
        hideLoading();
        showError('Failed to upload PDF: ' + error.message);
        throw error;
    }
}

async function generateExam(difficulty) {
    try {
        showLoading('Generating exam...');
        const response = await fetch(`${API_BASE_URL}/generate-exam`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: state.sessionId,
                difficulty: difficulty,
                num_questions: 10
            })
        });
        
        if (!response.ok) throw new Error('Failed to generate exam');
        
        const data = await response.json();
        state.currentExam = data;
        
        hideLoading();
        return data;
    } catch (error) {
        hideLoading();
        showError('Failed to generate exam: ' + error.message);
        throw error;
    }
}

async function submitExam() {
    const answers = Object.keys(state.answers).map(questionId => ({
        question_id: questionId,
        user_answer: state.answers[questionId]
    }));
    
    try {
        showLoading('Evaluating answers...');
        const response = await fetch(`${API_BASE_URL}/submit-answers`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: state.sessionId,
                exam_id: state.currentExam.exam_id,
                answers: answers,
                time_taken_minutes: Math.round((state.currentExam.time_limit_minutes * 60 - state.timeRemaining) / 60)
            })
        });
        
        if (!response.ok) throw new Error('Failed to submit exam');
        
        const data = await response.json();
        hideLoading();
        return data;
    } catch (error) {
        hideLoading();
        showError('Failed to submit exam: ' + error.message);
        throw error;
    }
}

async function getNextExamRecommendation(previousScore, previousDifficulty) {
    try {
        const response = await fetch(`${API_BASE_URL}/next-exam`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: state.sessionId,
                previous_score: previousScore,
                previous_difficulty: previousDifficulty
            })
        });
        
        if (!response.ok) throw new Error('Failed to get recommendation');
        
        return await response.json();
    } catch (error) {
        showError('Failed to get recommendation: ' + error.message);
        throw error;
    }
}

// Utility Functions
function showLoading(text = 'Loading...') {
    document.getElementById('loading-text').textContent = text;
    document.getElementById('loading-overlay').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading-overlay').classList.add('hidden');
}

function showError(message) {
    alert(message); // Simple error display for MVP
}

function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
        section.classList.add('hidden');
    });
    
    // Show the requested section
    const targetSection = document.getElementById(sectionId);
    targetSection.classList.remove('hidden');
    targetSection.classList.add('active');
}

// Timer Functions
function startTimer(minutes) {
    state.timeRemaining = minutes * 60;
    
    if (state.timer) clearInterval(state.timer);
    
    state.timer = setInterval(() => {
        state.timeRemaining--;
        
        const mins = Math.floor(state.timeRemaining / 60);
        const secs = state.timeRemaining % 60;
        
        document.getElementById('time-remaining').textContent = 
            `${mins}:${secs.toString().padStart(2, '0')}`;
        
        if (state.timeRemaining <= 0) {
            clearInterval(state.timer);
            submitExam();
        }
    }, 1000);
}

function stopTimer() {
    if (state.timer) {
        clearInterval(state.timer);
        state.timer = null;
    }
}

// UI Update Functions
function displayPDFInfo(data) {
    console.log('Displaying PDF info:', data);
    
    // Set summary text
    document.getElementById('pdf-summary').textContent = data.summary || 'PDF processed successfully. Content extracted for exam generation.';
    
    const topicsList = document.getElementById('topics-list');
    topicsList.innerHTML = '';
    
    // Handle topics - if empty, show default topics
    const topics = data.topics && data.topics.length > 0 ? data.topics : ['General Content', 'Main Topics', 'Key Concepts'];
    
    topics.forEach(topic => {
        const tag = document.createElement('div');
        tag.className = 'topic-tag';
        tag.textContent = topic;
        topicsList.appendChild(tag);
    });
    
    // Hide upload section and show PDF info section
    document.getElementById('upload-section').classList.remove('active');
    document.getElementById('upload-section').classList.add('hidden');
    document.getElementById('pdf-info-section').classList.remove('hidden');
    document.getElementById('pdf-info-section').classList.add('active');
    
    console.log('PDF info section should now be visible');
}

function displayExam(examData) {
    const container = document.getElementById('questions-container');
    container.innerHTML = '';
    
    state.currentQuestionIndex = 0;
    state.answers = {};
    
    // Set difficulty badge
    const badge = document.getElementById('difficulty-badge');
    badge.textContent = examData.difficulty;
    badge.className = `difficulty-badge ${examData.difficulty}`;
    
    // Display first question
    displayQuestion(0);
    
    // Start timer
    startTimer(examData.time_limit_minutes);
    
    showSection('exam-section');
}

function displayQuestion(index) {
    const question = state.currentExam.questions[index];
    const container = document.getElementById('questions-container');
    
    container.innerHTML = `
        <div class="question">
            <h3>Question ${index + 1}: ${question.question}</h3>
            ${renderQuestionOptions(question)}
        </div>
    `;
    
    // Update navigation
    document.getElementById('question-counter').textContent = 
        `${index + 1} / ${state.currentExam.questions.length}`;
    
    document.getElementById('prev-btn').disabled = index === 0;
    document.getElementById('next-btn').classList.toggle('hidden', 
        index === state.currentExam.questions.length - 1);
    document.getElementById('submit-exam-btn').classList.toggle('hidden',
        index < state.currentExam.questions.length - 1);
    
    // Update progress bar
    const progress = ((index + 1) / state.currentExam.questions.length) * 100;
    document.getElementById('progress').style.width = `${progress}%`;
}

function renderQuestionOptions(question) {
    if (question.question_type === 'multiple_choice') {
        return `
            <ul class="options">
                ${question.options.map(option => `
                    <li class="option ${state.answers[question.id] === option ? 'selected' : ''}"
                        onclick="selectAnswer('${question.id}', '${option.replace(/'/g, "\\'")}')">
                        <input type="radio" name="q${question.id}" 
                               ${state.answers[question.id] === option ? 'checked' : ''}>
                        ${option}
                    </li>
                `).join('')}
            </ul>
        `;
    } else if (question.question_type === 'true_false') {
        return `
            <ul class="options">
                <li class="option ${state.answers[question.id] === 'True' ? 'selected' : ''}"
                    onclick="selectAnswer('${question.id}', 'True')">
                    <input type="radio" name="q${question.id}" 
                           ${state.answers[question.id] === 'True' ? 'checked' : ''}>
                    True
                </li>
                <li class="option ${state.answers[question.id] === 'False' ? 'selected' : ''}"
                    onclick="selectAnswer('${question.id}', 'False')">
                    <input type="radio" name="q${question.id}" 
                           ${state.answers[question.id] === 'False' ? 'checked' : ''}>
                    False
                </li>
            </ul>
        `;
    } else { // short_answer
        return `
            <textarea class="short-answer" id="answer-${question.id}" 
                      placeholder="Type your answer here..."
                      oninput="selectAnswer('${question.id}', this.value)">${state.answers[question.id] || ''}</textarea>
        `;
    }
}

function selectAnswer(questionId, answer) {
    state.answers[questionId] = answer;
    
    // Update UI
    document.querySelectorAll('.option').forEach(opt => {
        opt.classList.remove('selected');
    });
    
    event.currentTarget?.classList.add('selected');
}

function displayResults(results) {
    stopTimer();
    
    // Display score
    document.getElementById('score-value').textContent = `${Math.round(results.score)}%`;
    
    // Display stats
    const correct = results.questions_evaluated.filter(q => q.correct).length;
    const incorrect = results.questions_evaluated.length - correct;
    
    document.getElementById('correct-count').textContent = correct;
    document.getElementById('incorrect-count').textContent = incorrect;
    document.getElementById('points-earned').textContent = results.points_earned;
    
    // Display feedback
    document.getElementById('feedback-text').textContent = results.feedback;
    
    // Display topics
    const strongTopics = document.getElementById('strong-topics');
    const weakTopics = document.getElementById('weak-topics');
    
    strongTopics.innerHTML = results.strong_topics.map(t => 
        `<div class="topic-tag">${t}</div>`).join('');
    weakTopics.innerHTML = results.weak_topics.map(t => 
        `<div class="topic-tag">${t}</div>`).join('');
    
    // Display suggestions
    const suggestionsList = document.getElementById('suggestions-list');
    suggestionsList.innerHTML = results.study_suggestions?.map(s => 
        `<li>${s}</li>`).join('') || '';
    
    // Get and display next recommendation
    getNextExamRecommendation(results.score, state.currentExam.difficulty)
        .then(rec => {
            document.getElementById('next-recommendation').textContent = rec.message;
        });
    
    showSection('results-section');
}

// Event Handlers
document.addEventListener('DOMContentLoaded', () => {
    // Upload handlers
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    
    uploadArea.addEventListener('click', () => fileInput.click());
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#667eea';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = '#ddd';
    });
    
    uploadArea.addEventListener('drop', async (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#ddd';
        
        const file = e.dataTransfer.files[0];
        console.log('File dropped:', file);
        
        if (file && file.type === 'application/pdf') {
            try {
                console.log('Uploading PDF...');
                const data = await uploadPDF(file);
                console.log('Upload response:', data);
                displayPDFInfo(data);
            } catch (error) {
                console.error('Upload error:', error);
                showError('Failed to upload PDF. Please try again.');
            }
        } else {
            showError('Please upload a PDF file');
        }
    });
    
    fileInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        console.log('File selected:', file);
        
        if (file) {
            try {
                console.log('Uploading PDF...');
                const data = await uploadPDF(file);
                console.log('Upload response:', data);
                displayPDFInfo(data);
            } catch (error) {
                console.error('Upload error:', error);
                showError('Failed to upload PDF. Please try again.');
            }
        }
    });
    
    // Start exam button
    document.getElementById('start-exam-btn').addEventListener('click', async () => {
        const examData = await generateExam('easy');
        displayExam(examData);
    });
    
    // Navigation buttons
    document.getElementById('prev-btn').addEventListener('click', () => {
        if (state.currentQuestionIndex > 0) {
            state.currentQuestionIndex--;
            displayQuestion(state.currentQuestionIndex);
        }
    });
    
    document.getElementById('next-btn').addEventListener('click', () => {
        if (state.currentQuestionIndex < state.currentExam.questions.length - 1) {
            state.currentQuestionIndex++;
            displayQuestion(state.currentQuestionIndex);
        }
    });
    
    // Submit exam button
    document.getElementById('submit-exam-btn').addEventListener('click', async () => {
        const unanswered = state.currentExam.questions.filter(q => 
            !state.answers[q.id]).length;
        
        if (unanswered > 0) {
            if (!confirm(`You have ${unanswered} unanswered questions. Submit anyway?`)) {
                return;
            }
        }
        
        const results = await submitExam();
        displayResults(results);
    });
    
    // Next exam button
    document.getElementById('next-exam-btn').addEventListener('click', async () => {
        const difficulty = document.getElementById('next-recommendation')
            .textContent.includes('harder') ? 'medium' : 
            document.getElementById('next-recommendation')
            .textContent.includes('easier') ? 'easy' : 
            state.currentExam.difficulty;
        
        const examData = await generateExam(difficulty);
        displayExam(examData);
    });
    
    // New PDF button
    document.getElementById('new-pdf-btn').addEventListener('click', () => {
        state = {
            sessionId: null,
            currentExam: null,
            currentQuestionIndex: 0,
            answers: {},
            timer: null,
            timeRemaining: 0
        };
        stopTimer();
        showSection('upload-section');
    });
});

// Add styles for short answer
const style = document.createElement('style');
style.textContent = `
    .short-answer {
        width: 100%;
        min-height: 100px;
        padding: 12px;
        border: 2px solid #e0e0e0;
        border-radius: 8px;
        font-family: inherit;
        font-size: 16px;
        resize: vertical;
    }
    
    .short-answer:focus {
        outline: none;
        border-color: #667eea;
    }
`;
document.head.appendChild(style);
