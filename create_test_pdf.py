"""
Create a test PDF file for testing the system
"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

def create_test_pdf():
    # Create a PDF with educational content
    pdf_filename = "test_document.pdf"
    c = canvas.Canvas(pdf_filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(100, height - 100, "Introduction to Machine Learning")
    
    # Content
    c.setFont("Helvetica", 12)
    y_position = height - 150
    
    content = [
        "Machine Learning is a subset of artificial intelligence that focuses on the development of algorithms and statistical models.",
        "",
        "Machine learning is defined as the ability of computers to learn from data without being explicitly programmed.",
        "",
        "There are three main types of machine learning:",
        "1. Supervised Learning: The algorithm learns from labeled training data.",
        "2. Unsupervised Learning: The algorithm finds patterns in unlabeled data.",
        "3. Reinforcement Learning: The algorithm learns through trial and error.",
        "",
        "A neural network is a computational model inspired by the human brain.",
        "Deep learning refers to neural networks with multiple hidden layers.",
        "",
        "The concept of gradient descent is fundamental to training machine learning models.",
        "Overfitting occurs when a model performs well on training data but poorly on new data.",
        "",
        "For example, a spam filter is a common application of machine learning.",
        "Another example is image recognition used in autonomous vehicles.",
        "",
        "Key principles include:",
        "- Data quality is crucial for model performance",
        "- Feature engineering can significantly improve results",
        "- Cross-validation helps evaluate model generalization",
        "",
        "Advanced concepts include ensemble methods and transfer learning.",
        "The bias-variance tradeoff is a fundamental concept in machine learning.",
    ]
    
    for line in content:
        if y_position < 100:
            c.showPage()
            c.setFont("Helvetica", 12)
            y_position = height - 100
        
        if line:
            # Handle long lines
            if len(line) > 80:
                lines = simpleSplit(line, "Helvetica", 12, width - 200)
                for l in lines:
                    c.drawString(100, y_position, l)
                    y_position -= 20
            else:
                c.drawString(100, y_position, line)
                y_position -= 20
        else:
            y_position -= 10
    
    c.save()
    print(f"Test PDF created: {pdf_filename}")
    return pdf_filename

if __name__ == "__main__":
    create_test_pdf()
