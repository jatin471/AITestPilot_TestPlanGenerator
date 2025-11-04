import io
import logging
from typing import BinaryIO
import PyPDF2
from docx import Document

logger = logging.getLogger(__name__)

def parse_pdf(file_content: BinaryIO) -> str:
    """
    Extract text content from a PDF file.
    
    Args:
        file_content: Binary file content
        
    Returns:
        Extracted text as string
    """
    try:
        pdf_reader = PyPDF2.PdfReader(file_content)
        text_content = []
        
        for page_num, page in enumerate(pdf_reader.pages):
            try:
                text = page.extract_text()
                if text.strip():
                    text_content.append(text)
            except Exception as e:
                logger.warning(f"Error extracting text from page {page_num}: {e}")
                continue
        
        full_text = "\n\n".join(text_content)
        logger.info(f"Successfully extracted {len(full_text)} characters from PDF")
        return full_text
    
    except Exception as e:
        logger.error(f"Error parsing PDF: {e}")
        raise ValueError(f"Failed to parse PDF file: {str(e)}")


def parse_docx(file_content: BinaryIO) -> str:
    """
    Extract text content from a DOCX file.
    
    Args:
        file_content: Binary file content
        
    Returns:
        Extracted text as string
    """
    try:
        doc = Document(file_content)
        text_content = []
        
        # Extract paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)
        
        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    text_content.append(row_text)
        
        full_text = "\n\n".join(text_content)
        logger.info(f"Successfully extracted {len(full_text)} characters from DOCX")
        return full_text
    
    except Exception as e:
        logger.error(f"Error parsing DOCX: {e}")
        raise ValueError(f"Failed to parse DOCX file: {str(e)}")


def parse_file(file_content: BinaryIO, filename: str) -> str:
    """
    Parse file content based on file extension.
    
    Args:
        file_content: Binary file content
        filename: Name of the file (used to determine type)
        
    Returns:
        Extracted text as string
    """
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return parse_pdf(file_content)
    elif filename_lower.endswith('.docx'):
        return parse_docx(file_content)
    else:
        raise ValueError(f"Unsupported file type. Please upload a PDF or DOCX file.")
