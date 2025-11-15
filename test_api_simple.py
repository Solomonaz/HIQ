"""
Simple test script for the PDF upload API
"""
import requests
import json

def test_upload_api():
    """Test the upload API endpoint"""
    
    # Create a simple test by sending a minimal PDF-like file
    # This tests if the API endpoint is working
    
    url = "http://localhost:8000/api/upload-pdf"
    
    # Create a minimal PDF file content (PDF header)
    pdf_content = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length 44 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Test PDF) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f\n0000000009 00000 n\n0000000058 00000 n\n0000000115 00000 n\n0000000203 00000 n\ntrailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n291\n%%EOF"
    
    # Save as a test PDF file
    with open("minimal_test.pdf", "wb") as f:
        f.write(pdf_content)
    
    print("Created minimal test PDF")
    
    # Test the upload
    try:
        with open("minimal_test.pdf", "rb") as f:
            files = {"file": ("test.pdf", f, "application/pdf")}
            print("Sending request to API...")
            response = requests.post(url, files=files)
            
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("Success! Response:")
            print(json.dumps(data, indent=2))
        else:
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"Error occurred: {e}")

if __name__ == "__main__":
    test_upload_api()
