"""
LawDecode AI - PDF Reader Module
Handles PDF file upload and text extraction
"""

import pdfplumber
import io
import streamlit as st
from typing import Optional, Tuple


def extract_text_from_pdf(pdf_file) -> Tuple[str, dict]:
    """
    Extract text content from an uploaded PDF file
    
    Args:
        pdf_file: Streamlit uploaded file object
    
    Returns:
        Tuple of (extracted_text: str, metadata: dict)
    """
    extracted_text = ""
    metadata = {
        "total_pages": 0,
        "pages_with_text": 0,
        "total_characters": 0,
        "extraction_status": "success"
    }
    
    try:
        # Read file bytes
        pdf_bytes = pdf_file.read()
        pdf_file.seek(0)  # Reset file pointer for potential re-reading
        
        # Use pdfplumber for extraction
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            metadata["total_pages"] = len(pdf.pages)
            
            page_texts = []
            
            for page_num, page in enumerate(pdf.pages, 1):
                # Extract text from page
                page_text = page.extract_text()
                
                if page_text and page_text.strip():
                    metadata["pages_with_text"] += 1
                    # Add page marker for better context
                    page_texts.append(f"\n--- PAGE {page_num} ---\n{page_text.strip()}")
                else:
                    page_texts.append(f"\n--- PAGE {page_num} ---\n[No extractable text on this page]")
            
            # Combine all page texts
            extracted_text = "\n".join(page_texts)
            metadata["total_characters"] = len(extracted_text)
            
    except Exception as e:
        metadata["extraction_status"] = f"error: {str(e)}"
        extracted_text = f"Error extracting PDF: {str(e)}"
    
    return extracted_text, metadata


def get_pdf_preview(pdf_text: str, max_chars: int = 500) -> str:
    """
    Get a preview of the extracted PDF text
    
    Args:
        pdf_text: Full extracted text
        max_chars: Maximum characters for preview
    
    Returns:
        str: Truncated preview text
    """
    if len(pdf_text) <= max_chars:
        return pdf_text
    
    # Find last complete sentence within limit
    preview = pdf_text[:max_chars]
    last_period = preview.rfind('.')
    
    if last_period > max_chars * 0.7:  # If there's a period in the last 30%
        preview = preview[:last_period + 1]
    
    return preview + "..."


def validate_pdf(pdf_file) -> Tuple[bool, str]:
    """
    Validate the uploaded PDF file
    
    Args:
        pdf_file: Streamlit uploaded file object
    
    Returns:
        Tuple of (is_valid: bool, message: str)
    """
    if pdf_file is None:
        return False, "No file uploaded"
    
    # Check file size (limit to 10MB)
    file_size_mb = pdf_file.size / (1024 * 1024)
    if file_size_mb > 10:
        return False, f"File too large ({file_size_mb:.1f}MB). Maximum size is 10MB."
    
    # Check file type
    if not pdf_file.name.lower().endswith('.pdf'):
        return False, "Please upload a PDF file (.pdf extension required)"
    
    return True, "✅ File validated successfully"


def chunk_text(text: str, chunk_size: int = 4000, overlap: int = 200) -> list:
    """
    Split large text into overlapping chunks for LLM processing
    Useful for very long PDF documents
    
    Args:
        text: Full document text
        chunk_size: Maximum characters per chunk
        overlap: Overlap between chunks for context continuity
    
    Returns:
        list: List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Don't split in middle of a word
        if end < len(text):
            # Find last space before chunk_size
            last_space = text.rfind(' ', start, end)
            if last_space > start:
                end = last_space
        
        chunks.append(text[start:end].strip())
        start = end - overlap  # Overlap for context
        
        if start >= len(text):
            break
    
    return chunks


def format_pdf_metadata(metadata: dict, filename: str) -> str:
    """
    Format PDF metadata for display
    
    Args:
        metadata: Dictionary with PDF metadata
        filename: Name of the uploaded file
    
    Returns:
        str: Formatted metadata string
    """
    status_icon = "✅" if metadata["extraction_status"] == "success" else "⚠️"
    
    return f"""
    {status_icon} **{filename}**
    - 📄 Total Pages: {metadata['total_pages']}
    - 📝 Pages with Text: {metadata['pages_with_text']}
    - 📊 Characters Extracted: {metadata['total_characters']:,}
    - 🔄 Status: {metadata['extraction_status'].title()}
    """