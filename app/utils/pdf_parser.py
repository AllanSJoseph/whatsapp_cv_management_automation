#PDF Parser specifically for CVs
from PyPDF2 import PdfReader

def extract_raw_data(pdf_path: str) -> str:
    """Extract raw text data from a PDF file."""
    reader = PdfReader(pdf_path)
    text = ""
    
    for page in reader.pages:
        text += page.extract_text() + "\n"
    
    return text
