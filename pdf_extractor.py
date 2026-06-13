"""
PDF Text Extraction Module
Uses PyPDF to extract raw text from uploaded PDF files.
"""

from pypdf import PdfReader
import io


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract all text from an uploaded PDF file.
    
    Args:
        uploaded_file: Streamlit UploadedFile object
        
    Returns:
        Combined text from all pages of the PDF
    """
    reader = PdfReader(io.BytesIO(uploaded_file.read()))
    
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    
    return text.strip()
