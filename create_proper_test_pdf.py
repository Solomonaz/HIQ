"""
Create a proper test PDF with actual content using reportlab
"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

def create_test_pdf():
    # Create a PDF with actual content
    c = canvas.Canvas("test_content.pdf", pagesize=letter)
    width, height = letter
    
    # Add title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(100, height - 100, "Introduction to Machine Learning")
    
    # Add content
    c.setFont("Helvetica", 12)
    y_position = height - 150
    
    content = """
Machine Learning is a subset of artificial intelligence that focuses on the development of algorithms and statistical models that enable computer systems to improve their performance on a specific task through experience. Machine Learning algorithms learn from data without being explicitly programmed.

There are three main types of machine learning:

1. Supervised Learning: The algorithm learns from labeled training data. Each example in the training set consists of input data and the desired output. Common algorithms include Linear Regression, Decision Trees, and Neural Networks.

2. Unsupervised Learning: The algorithm learns patterns from unlabeled data. The system tries to find hidden patterns or structures in the data. Examples include K-Means Clustering and Principal Component Analysis.

3. Reinforcement Learning: The algorithm learns through interaction with an environment. It receives rewards or penalties based on its actions and learns to maximize the cumulative reward.

Key Concepts in Machine Learning:

Feature Engineering is the process of selecting and transforming variables for use in machine learning models. Good features are informative, discriminating, and independent.

Training Data refers to the dataset used to train the machine learning model. It should be representative of the problem space and large enough to capture patterns.

Model Evaluation involves assessing how well a machine learning model performs. Common metrics include accuracy, precision, recall, and F1-score.

Overfitting occurs when a model learns the training data too well, including noise and outliers, resulting in poor performance on new data.

Cross-validation is a technique used to assess how well a model generalizes to unseen data by splitting the dataset into multiple subsets.

Applications of Machine Learning:

Natural Language Processing enables computers to understand, interpret, and generate human language. Applications include sentiment analysis, machine translation, and chatbots.

Computer Vision allows machines to interpret and understand visual information from the world. Uses include facial recognition, object detection, and autonomous vehicles.

Recommendation Systems predict user preferences and suggest relevant items. They are widely used in e-commerce, streaming services, and social media platforms.
"""
    
    # Split content into lines that fit on the page
    lines = content.split('\n')
    
    for line in lines:
        if line.strip():
            # Handle long lines by wrapping
            if len(line) > 80:
                wrapped = simpleSplit(line, "Helvetica", 12, 450)
                for wrap_line in wrapped:
                    c.drawString(100, y_position, wrap_line)
                    y_position -= 20
                    if y_position < 100:
                        c.showPage()
                        c.setFont("Helvetica", 12)
                        y_position = height - 50
            else:
                c.drawString(100, y_position, line)
                y_position -= 20
                if y_position < 100:
                    c.showPage()
                    c.setFont("Helvetica", 12)
                    y_position = height - 50
    
    # Save the PDF
    c.save()
    print("✅ Created test_content.pdf with actual content")

if __name__ == "__main__":
    create_test_pdf()
