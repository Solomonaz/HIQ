"""
PDF Processing Service for extracting text and content from PDFs
"""
import io
import re
from typing import List, Dict, Any
import PyPDF2
from pathlib import Path


class PDFProcessor:
    """Service for processing PDF files and extracting content"""
    
    @staticmethod
    def extract_text_from_pdf(pdf_file: bytes) -> Dict[str, Any]:
        """
        Extract text content from PDF file
        
        Args:
            pdf_file: PDF file content in bytes
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            # Create a PDF reader object
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file))
            
            # Extract text from all pages
            full_text = ""
            page_texts = []
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                page_text = page.extract_text()
                page_texts.append(page_text)
                full_text += page_text + "\n\n"
            
            # Clean up the text
            full_text = PDFProcessor._clean_text(full_text)
            
            # Extract metadata
            metadata = {
                "num_pages": len(pdf_reader.pages),
                "page_texts": page_texts,
                "total_characters": len(full_text),
                "total_words": len(full_text.split()),
            }
            
            # Try to extract document info if available
            if pdf_reader.metadata:
                metadata["pdf_metadata"] = {
                    "title": pdf_reader.metadata.get('/Title', 'Unknown'),
                    "author": pdf_reader.metadata.get('/Author', 'Unknown'),
                    "subject": pdf_reader.metadata.get('/Subject', 'Unknown'),
                    "creator": pdf_reader.metadata.get('/Creator', 'Unknown'),
                }
            
            return {
                "text": full_text,
                "metadata": metadata,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "text": "",
                "metadata": {},
                "status": "error",
                "error_message": str(e)
            }
    
    @staticmethod
    def _clean_text(text: str) -> str:
        """
        Clean and normalize extracted text
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might interfere with processing
        text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F-\x9F]', '', text)
        
        # Fix common OCR issues
        text = text.replace('ﬁ', 'fi')
        text = text.replace('ﬂ', 'fl')
        text = text.replace('™', 'TM')
        text = text.replace('®', '(R)')
        
        # Trim whitespace
        text = text.strip()
        
        return text
    
    @staticmethod
    def extract_sections(text: str) -> Dict[str, List[str]]:
        """
        Extract different sections from the text
        
        Args:
            text: Cleaned text content
            
        Returns:
            Dictionary of extracted sections
        """
        sections = {
            "headings": [],
            "paragraphs": [],
            "bullet_points": [],
            "numbered_lists": [],
            "definitions": [],
            "examples": [],
            "key_terms": []
        }
        
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect headings (lines that are shorter and might be titles)
            if len(line) < 100 and line[0].isupper() and not line.endswith('.'):
                sections["headings"].append(line)
            
            # Detect bullet points
            elif line.startswith(('•', '-', '*', '→', '●')):
                sections["bullet_points"].append(line)
            
            # Detect numbered lists
            elif re.match(r'^\d+\.', line) or re.match(r'^[a-z]\)', line):
                sections["numbered_lists"].append(line)
            
            # Detect definitions (look for "is", "means", "refers to" patterns)
            elif any(phrase in line.lower() for phrase in [' is defined as ', ' means ', ' refers to ']):
                sections["definitions"].append(line)
            
            # Detect examples
            elif line.lower().startswith(('for example', 'e.g.', 'example:', 'for instance')):
                sections["examples"].append(line)
            
            # Regular paragraphs
            elif len(line) > 50:
                sections["paragraphs"].append(line)
        
        # Extract key terms (capitalized words that appear frequently)
        words = text.split()
        word_freq = {}
        
        for word in words:
            if word[0].isupper() and len(word) > 3:
                word_clean = re.sub(r'[^\w]', '', word)
                word_freq[word_clean] = word_freq.get(word_clean, 0) + 1
        
        # Get top key terms
        key_terms = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:20]
        sections["key_terms"] = [term[0] for term in key_terms if term[1] > 2]
        
        return sections
    
    @staticmethod
    def identify_topics(text: str, sections: Dict[str, List[str]]) -> List[str]:
        """
        Identify main topics from the text
        
        Args:
            text: Full text content
            sections: Extracted sections
            
        Returns:
            List of identified topics
        """
        topics = []
        
        # Start with headings as potential topics
        topics.extend(sections.get("headings", [])[:10])
        
        # Add key terms that might be topics
        key_terms = sections.get("key_terms", [])
        for term in key_terms[:5]:
            if term not in topics:
                topics.append(term)
        
        # Look for chapter or section indicators
        chapter_patterns = [
            r'Chapter \d+[:\s]+([^\n]+)',
            r'Section \d+[:\s]+([^\n]+)',
            r'Unit \d+[:\s]+([^\n]+)',
            r'Part \d+[:\s]+([^\n]+)',
            r'Module \d+[:\s]+([^\n]+)',
        ]
        
        for pattern in chapter_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            topics.extend(matches)
        
        # Clean and deduplicate topics
        cleaned_topics = []
        for topic in topics:
            topic = topic.strip()
            if len(topic) > 3 and len(topic) < 100:
                if topic not in cleaned_topics:
                    cleaned_topics.append(topic)
        
        return cleaned_topics[:15]  # Return top 15 topics
    
    @staticmethod
    def create_summary(text: str, max_length: int = 500) -> str:
        """
        Create a brief summary of the text
        
        Args:
            text: Full text content
            max_length: Maximum length of summary
            
        Returns:
            Summary string
        """
        # For MVP, we'll create a simple summary
        # In production, this would use AI for better summarization
        
        sentences = re.split(r'[.!?]+', text)
        summary_sentences = []
        current_length = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and len(sentence) > 20:
                if current_length + len(sentence) > max_length:
                    break
                summary_sentences.append(sentence)
                current_length += len(sentence)
                if len(summary_sentences) >= 5:
                    break
        
        summary = '. '.join(summary_sentences)
        if summary and not summary.endswith('.'):
            summary += '.'
        
        return summary if summary else "Document content extracted successfully."
