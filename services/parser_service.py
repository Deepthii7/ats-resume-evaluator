"""
parser_service.py
=================
Handles text extraction from PDF and DOCX resume files.

Approach:
- PDF: Try pdfplumber first (better for text-based PDFs)
        Fallback to PyMuPDF (fitz) if pdfplumber fails
- DOCX: Use python-docx library
"""

import os


def parse_resume(file_path: str) -> str:
    """
    Extract raw text from a resume file.

    Args:
        file_path: Absolute path to the uploaded resume file

    Returns:
        Extracted text as a string

    Raises:
        ValueError: If the file format is unsupported
        RuntimeError: If text extraction fails
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = file_path.rsplit(".", 1)[-1].lower()

    if extension == "pdf":
        return _parse_pdf(file_path)
    elif extension == "docx":
        return _parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: .{extension}")


def _parse_pdf(file_path: str) -> str:
    """
    Extract text from a PDF file.
    Tries pdfplumber first, then falls back to PyMuPDF.
    """
    text = ""

    # Method 1: pdfplumber (preferred - handles most text PDFs well)
    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        if text.strip():
            return text.strip()

    except Exception as e:
        print(f"[pdfplumber] Failed: {e}. Trying PyMuPDF...")

    # Method 2: PyMuPDF fallback
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()

        if text.strip():
            return text.strip()

    except Exception as e:
        raise RuntimeError(f"Failed to extract text from PDF: {e}")

    raise RuntimeError("PDF appears to be empty or image-based. Cannot extract text.")


def _parse_docx(file_path: str) -> str:
    """
    Extract text from a DOCX file using python-docx.
    Extracts text from paragraphs and tables.
    """
    try:
        from docx import Document

        doc = Document(file_path)
        text_parts = []

        # Extract paragraph text
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text.strip())

        # Also extract text from tables (skills sections are often in tables)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text.strip())

        full_text = "\n".join(text_parts)

        if not full_text.strip():
            raise RuntimeError("DOCX file appears to be empty.")

        return full_text.strip()

    except Exception as e:
        raise RuntimeError(f"Failed to extract text from DOCX: {e}")
