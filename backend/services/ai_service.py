"""
AI Service for content extraction, question generation, and answer evaluation
"""
import os
import json
import random
import uuid
from typing import List, Dict, Any, Tuple
from datetime import datetime
import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI client
openai.api_key = os.getenv("OPENAI_API_KEY")
# openai.api_key = os.getenv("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")


class AIService:
    """Service for AI-powered content analysis and question generation"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.demo_mode = not self.api_key or self.api_key == "your_openai_api_key_here"
        
        if self.demo_mode:
            print("Warning: Running in DEMO mode without OpenAI API")
        else:
            openai.api_key = self.api_key
    
    def analyze_content(self, text: str, topics: List[str]) -> Dict[str, Any]:
        """
        Analyze PDF content using AI to extract key concepts
        """
        # For MVP, we'll use a simplified approach
        # In production, this would use OpenAI API for better analysis
        
        concepts = {
            "main_topics": topics[:5] if topics else ["General Knowledge"],
            "key_concepts": self._extract_key_concepts(text),
            "learning_objectives": self._identify_learning_objectives(text),
            "difficulty_areas": self._identify_difficulty_areas(text)
        }
        
        return concepts
    
    def _extract_key_concepts(self, text: str) -> List[str]:
        """Extract key concepts from text"""
        # Simple extraction for MVP
        concepts = []
        
        # Look for definitions and important terms
        lines = text.split('.')
        for line in lines[:50]:  # Limit to first 50 sentences
            if any(phrase in line.lower() for phrase in ['is', 'are', 'means', 'defined as']):
                if len(line) < 200:
                    concepts.append(line.strip())
        
        return concepts[:10]
    
    def _identify_learning_objectives(self, text: str) -> List[str]:
        """Identify potential learning objectives"""
        objectives = []
        
        # Look for action words that indicate objectives
        action_words = ['understand', 'learn', 'identify', 'explain', 'describe', 
                       'analyze', 'compare', 'evaluate', 'apply', 'demonstrate']
        
        lines = text.lower().split('.')
        for line in lines:
            if any(word in line for word in action_words):
                if len(line) < 150:
                    objectives.append(line.strip())
        
        return objectives[:5]
    
    def _identify_difficulty_areas(self, text: str) -> List[str]:
        """Identify potentially difficult areas"""
        # For MVP, we'll identify technical terms and complex concepts
        difficulty_indicators = ['complex', 'advanced', 'technical', 'formula', 
                               'equation', 'theorem', 'principle', 'law']
        
        difficult_areas = []
        lines = text.lower().split('.')
        
        for line in lines:
            if any(indicator in line for indicator in difficulty_indicators):
                if len(line) < 200:
                    difficult_areas.append(line.strip())
        
        return difficult_areas[:5]
    
    def generate_exam(self, content: str, topics: List[str], 
                     difficulty: str, num_questions: int = 10) -> List[Dict[str, Any]]:
        """
        Generate exam questions based on content and difficulty
        """
        questions = []
        
        # Extract content sections for question generation
        sections = self._extract_content_sections(content)
        
        # Generate different types of questions
        question_types = ["multiple_choice", "true_false", "short_answer"]
        questions_per_type = num_questions // len(question_types)
        
        for q_type in question_types:
            for i in range(questions_per_type):
                question = self._generate_question(
                    sections, topics, difficulty, q_type
                )
                if question:
                    questions.append(question)
        
        # Fill remaining slots with random question types
        while len(questions) < num_questions:
            q_type = random.choice(question_types)
            question = self._generate_question(sections, topics, difficulty, q_type)
            if question:
                questions.append(question)
        
        return questions[:num_questions]
    
    def _extract_content_sections(self, content: str) -> Dict[str, List[str]]:
        """Extract different sections for question generation"""
        sections = {
            "facts": [],
            "definitions": [],
            "concepts": [],
            "examples": []
        }
        
        sentences = content.split('.')
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 20:
                continue
            
            # Categorize sentences
            if any(word in sentence.lower() for word in ['is', 'are', 'was', 'were']):
                sections["facts"].append(sentence)
            
            if any(word in sentence.lower() for word in ['defined as', 'means', 'refers to']):
                sections["definitions"].append(sentence)
            
            if any(word in sentence.lower() for word in ['concept', 'principle', 'theory']):
                sections["concepts"].append(sentence)
            
            if any(word in sentence.lower() for word in ['example', 'instance', 'such as']):
                sections["examples"].append(sentence)
        
        return sections
    
    def _generate_question(self, sections: Dict[str, List[str]], topics: List[str],
                          difficulty: str, question_type: str) -> Dict[str, Any]:
        """Generate a single question based on parameters"""
        
        question_id = str(uuid.uuid4())
        topic = random.choice(topics) if topics else "General"
        
        if question_type == "multiple_choice":
            return self._generate_multiple_choice(sections, topic, difficulty, question_id)
        elif question_type == "true_false":
            return self._generate_true_false(sections, topic, difficulty, question_id)
        else:  # short_answer
            return self._generate_short_answer(sections, topic, difficulty, question_id)
    
    def _generate_multiple_choice(self, sections: Dict[str, List[str]], 
                                 topic: str, difficulty: str, question_id: str) -> Dict[str, Any]:
        """Generate multiple choice question"""
        
        # Select a fact or definition to base the question on
        source_sections = sections["facts"] + sections["definitions"]
        if not source_sections:
            # Fallback to a generic question if no content available
            return {
                "id": question_id,
                "question": f"What is an important aspect of {topic}?",
                "options": [
                    f"{topic} is a fundamental concept in the subject",
                    f"{topic} has no relevance to the material",
                    f"{topic} is only mentioned briefly",
                    f"{topic} is not covered in this content"
                ],
                "question_type": "multiple_choice",
                "difficulty": difficulty,
                "topic": topic,
                "correct_answer": f"{topic} is a fundamental concept in the subject",
                "points": {"easy": 1, "medium": 2, "hard": 3}[difficulty]
            }
        
        source = random.choice(source_sections)
        
        # Create question based on difficulty
        if difficulty == "easy":
            question_text = f"Which of the following is true about {topic}?"
            correct_answer = source
            wrong_answers = self._generate_wrong_answers(source, source_sections, 3)
        elif difficulty == "medium":
            # Extract key terms from source
            words = source.split()
            if len(words) > 5:
                key_term = ' '.join(words[:3])
                question_text = f"What best describes {key_term}?"
                correct_answer = source
                wrong_answers = self._generate_wrong_answers(source, source_sections, 3)
            else:
                question_text = f"Which statement about {topic} is correct?"
                correct_answer = source
                wrong_answers = self._generate_wrong_answers(source, source_sections, 3)
        else:  # hard
            question_text = f"Analyze the following about {topic} and select the most accurate statement:"
            correct_answer = source
            wrong_answers = self._generate_wrong_answers(source, source_sections, 3)
        
        options = [correct_answer] + wrong_answers
        random.shuffle(options)
        
        return {
            "id": question_id,
            "question": question_text,
            "options": options,
            "question_type": "multiple_choice",
            "difficulty": difficulty,
            "topic": topic,
            "correct_answer": correct_answer,
            "points": {"easy": 1, "medium": 2, "hard": 3}[difficulty]
        }
    
    def _generate_wrong_answers(self, correct: str, all_sources: List[str], 
                               count: int) -> List[str]:
        """Generate plausible wrong answers"""
        wrong_answers = []
        
        # Get other sentences as wrong answers
        other_sentences = [s for s in all_sources if s != correct]
        
        # If not enough different sentences, create variations
        if len(other_sentences) >= count:
            wrong_answers = random.sample(other_sentences, count)
        else:
            wrong_answers = other_sentences.copy()
            
            # Generate variations
            variations = [
                "This statement is not provided in the content.",
                "This information is not accurately represented.",
                "This concept is not correctly defined.",
                "This description does not match the content."
            ]
            
            while len(wrong_answers) < count:
                wrong_answers.append(random.choice(variations))
        
        return wrong_answers[:count]
    
    def _generate_true_false(self, sections: Dict[str, List[str]], 
                            topic: str, difficulty: str, question_id: str) -> Dict[str, Any]:
        """Generate true/false question"""
        
        # Select a statement
        all_statements = sections["facts"] + sections["definitions"] + sections["concepts"]
        if not all_statements:
            # Fallback to a generic question if no content available
            return {
                "id": question_id,
                "question": f"True or False: {topic} is an important concept covered in this material",
                "options": ["True", "False"],
                "question_type": "true_false",
                "difficulty": difficulty,
                "topic": topic,
                "correct_answer": "True",
                "points": {"easy": 1, "medium": 2, "hard": 3}[difficulty]
            }
        
        statement = random.choice(all_statements)
        
        # Randomly decide if we'll present it as true or false
        is_true = random.choice([True, False])
        
        if is_true:
            question_text = statement
            correct_answer = "True"
        else:
            # Modify statement to make it false
            question_text = self._make_statement_false(statement)
            correct_answer = "False"
        
        return {
            "id": question_id,
            "question": f"True or False: {question_text}",
            "options": ["True", "False"],
            "question_type": "true_false",
            "difficulty": difficulty,
            "topic": topic,
            "correct_answer": correct_answer,
            "points": {"easy": 1, "medium": 2, "hard": 3}[difficulty]
        }
    
    def _make_statement_false(self, statement: str) -> str:
        """Modify a statement to make it false"""
        # Simple negation for MVP
        negation_words = {
            " is ": " is not ",
            " are ": " are not ",
            " can ": " cannot ",
            " will ": " will not ",
            " does ": " does not ",
            " always ": " never ",
            " all ": " no ",
            " increase": " decrease",
            " higher": " lower",
            " more": " less"
        }
        
        modified = statement
        for original, replacement in negation_words.items():
            if original in modified:
                modified = modified.replace(original, replacement, 1)
                break
        
        # If no modification was made, add "not" 
        if modified == statement:
            words = statement.split()
            if len(words) > 3:
                words.insert(2, "not")
                modified = " ".join(words)
        
        return modified
    
    def _generate_short_answer(self, sections: Dict[str, List[str]], 
                              topic: str, difficulty: str, question_id: str) -> Dict[str, Any]:
        """Generate short answer question"""
        
        # Use definitions and concepts for short answer questions
        source_sections = sections["definitions"] + sections["concepts"]
        if not source_sections:
            source_sections = sections["facts"]
        
        if not source_sections:
            # Fallback to a generic question if no content available
            return {
                "id": question_id,
                "question": f"In your own words, briefly describe what you know about {topic}",
                "options": None,  # No options for short answer
                "question_type": "short_answer",
                "difficulty": difficulty,
                "topic": topic,
                "correct_answer": f"{topic} is a key concept that should be understood from the material provided",
                "points": {"easy": 2, "medium": 3, "hard": 5}[difficulty]
            }
        
        source = random.choice(source_sections)
        
        # Extract key term from the source
        words = source.split()
        
        if "defined as" in source:
            parts = source.split("defined as")
            if len(parts) == 2:
                term = parts[0].strip()
                definition = parts[1].strip()
                question_text = f"Define {term}"
                correct_answer = definition
            else:
                question_text = f"Explain the concept related to {topic}"
                correct_answer = source
        elif len(words) > 5:
            key_phrase = ' '.join(words[:4])
            question_text = f"What is {key_phrase}?"
            correct_answer = source
        else:
            question_text = f"Briefly explain {topic}"
            correct_answer = source
        
        return {
            "id": question_id,
            "question": question_text,
            "options": None,  # No options for short answer
            "question_type": "short_answer",
            "difficulty": difficulty,
            "topic": topic,
            "correct_answer": correct_answer,
            "points": {"easy": 2, "medium": 3, "hard": 5}[difficulty]
        }
    
    def evaluate_answers(self, questions: List[Dict[str, Any]], 
                        answers: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Evaluate user answers against correct answers
        """
        evaluations = []
        total_points = 0
        earned_points = 0
        topic_performance = {}
        
        # Create answer lookup
        answer_lookup = {a["question_id"]: a["user_answer"] for a in answers}
        
        for question in questions:
            q_id = question["id"]
            user_answer = answer_lookup.get(q_id, "")
            correct_answer = question["correct_answer"]
            points = question["points"]
            topic = question["topic"]
            
            # Evaluate based on question type
            if question["question_type"] == "multiple_choice":
                is_correct = user_answer.strip() == correct_answer.strip()
            elif question["question_type"] == "true_false":
                is_correct = user_answer.upper() == correct_answer.upper()
            else:  # short_answer
                # For MVP, we do simple comparison. In production, use AI
                is_correct = self._evaluate_short_answer(user_answer, correct_answer)
            
            # Calculate points
            points_earned = points if is_correct else 0
            earned_points += points_earned
            total_points += points
            
            # Track topic performance
            if topic not in topic_performance:
                topic_performance[topic] = {"correct": 0, "total": 0}
            topic_performance[topic]["total"] += 1
            if is_correct:
                topic_performance[topic]["correct"] += 1
            
            # Create evaluation
            evaluation = {
                "question_id": q_id,
                "question": question["question"],
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "correct": is_correct,
                "explanation": self._generate_explanation(question, user_answer, is_correct),
                "points_earned": points_earned,
                "points_possible": points,
                "topic": topic
            }
            evaluations.append(evaluation)
        
        # Calculate overall score
        score = (earned_points / total_points * 100) if total_points > 0 else 0
        
        # Identify weak and strong topics
        weak_topics = []
        strong_topics = []
        
        for topic, performance in topic_performance.items():
            accuracy = performance["correct"] / performance["total"] if performance["total"] > 0 else 0
            if accuracy < 0.5:
                weak_topics.append(topic)
            elif accuracy >= 0.8:
                strong_topics.append(topic)
        
        # Get difficulty recommendation
        difficulty_rec = self.get_difficulty_recommendation(score)
        
        return {
            "score": round(score, 2),
            "points_earned": earned_points,
            "points_possible": total_points,
            "questions_evaluated": evaluations,
            "weak_topics": weak_topics,
            "strong_topics": strong_topics,
            "difficulty_recommendation": difficulty_rec,
            "feedback": self._generate_feedback(score, weak_topics),
            "study_suggestions": self._generate_study_suggestions(weak_topics, evaluations)
        }
    
    def _evaluate_short_answer(self, user_answer: str, correct_answer: str) -> bool:
        """Evaluate short answer (simple for MVP)"""
        # Normalize both answers
        user_normalized = user_answer.lower().strip()
        correct_normalized = correct_answer.lower().strip()
        
        # Check for exact match
        if user_normalized == correct_normalized:
            return True
        
        # Check if key words are present
        correct_words = set(correct_normalized.split())
        user_words = set(user_normalized.split())
        
        # If user answer contains at least 70% of correct answer words
        if len(correct_words) > 0:
            overlap = len(correct_words.intersection(user_words))
            if overlap / len(correct_words) >= 0.7:
                return True
        
        return False
    
    def _generate_explanation(self, question: Dict[str, Any], 
                            user_answer: str, is_correct: bool) -> str:
        """Generate explanation for the answer"""
        if is_correct:
            return f"Correct! {question['correct_answer']}"
        else:
            if question["question_type"] == "multiple_choice":
                return f"Incorrect. The correct answer is: {question['correct_answer']}"
            elif question["question_type"] == "true_false":
                explanation = f"The statement is {question['correct_answer']}. "
                if question['correct_answer'] == "False":
                    explanation += "The correct information should be reviewed in the source material."
                return explanation
            else:  # short_answer
                return f"The expected answer was: {question['correct_answer']}"
    
    def _generate_feedback(self, score: float, weak_topics: List[str]) -> str:
        """Generate overall feedback based on performance"""
        if score >= 80:
            feedback = "Excellent performance! You have a strong grasp of the material."
        elif score >= 60:
            feedback = "Good effort! You understand most concepts but there's room for improvement."
        elif score >= 40:
            feedback = "Fair performance. Consider reviewing the material more thoroughly."
        else:
            feedback = "This was challenging. Don't worry - let's focus on building your understanding step by step."
        
        if weak_topics:
            feedback += f" Pay special attention to: {', '.join(weak_topics)}."
        
        return feedback
    
    def _generate_study_suggestions(self, weak_topics: List[str], 
                                  evaluations: List[Dict[str, Any]]) -> List[str]:
        """Generate study suggestions based on performance"""
        suggestions = []
        
        if weak_topics:
            suggestions.append(f"Focus on these topics: {', '.join(weak_topics)}")
        
        # Find patterns in wrong answers
        wrong_types = {}
        for eval in evaluations:
            if not eval["correct"]:
                q_type = eval.get("question_type", "unknown")
                wrong_types[q_type] = wrong_types.get(q_type, 0) + 1
        
        if wrong_types:
            most_missed = max(wrong_types.items(), key=lambda x: x[1])[0]
            if most_missed == "multiple_choice":
                suggestions.append("Practice reading all options carefully before selecting an answer")
            elif most_missed == "true_false":
                suggestions.append("Pay attention to absolute terms like 'always' and 'never'")
            elif most_missed == "short_answer":
                suggestions.append("Try to include key terms and definitions in your answers")
        
        # Add general suggestions
        if len(suggestions) < 3:
            suggestions.extend([
                "Review the source material focusing on definitions and key concepts",
                "Create summary notes for each main topic",
                "Practice explaining concepts in your own words"
            ])
        
        return suggestions[:3]
    
    def get_difficulty_recommendation(self, score: float) -> str:
        """Get difficulty recommendation based on score"""
        if score >= 80:
            return "harder"
        elif score >= 50:
            return "same"
        else:
            return "easier"
    
    def get_next_exam_recommendation(self, score: float, current_difficulty: str,
                                   exam_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get recommendation for next exam"""
        # Determine next difficulty
        if score >= 80:
            if current_difficulty == "easy":
                next_difficulty = "medium"
            elif current_difficulty == "medium":
                next_difficulty = "hard"
            else:
                next_difficulty = "hard"
            message = "Great job! Let's challenge you with harder questions."
            action = "Proceed to more advanced material"
        elif score >= 50:
            next_difficulty = current_difficulty
            message = "Good progress! Let's continue practicing at this level."
            action = "Reinforce current concepts with more practice"
        else:
            if current_difficulty == "hard":
                next_difficulty = "medium"
            elif current_difficulty == "medium":
                next_difficulty = "easy"
            else:
                next_difficulty = "easy"
            message = "Let's review the basics to build a stronger foundation."
            action = "Focus on fundamental concepts"
        
        # Analyze exam history for patterns
        avg_score = 0
        if exam_history:
            scores = [exam.get("score", 0) for exam in exam_history[-3:]]
            avg_score = sum(scores) / len(scores)
        
        progress = "improving" if score > avg_score else "needs more practice"
        
        return {
            "next_difficulty": next_difficulty,
            "message": message,
            "recommended_action": action,
            "topics_to_focus": [],  # Will be populated from evaluation
            "estimated_questions": 10,
            "progress_summary": f"Your recent performance shows you are {progress}."
        }
