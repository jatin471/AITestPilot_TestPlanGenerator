from fastapi import APIRouter, UploadFile, File, HTTPException
from services import file_parser, unified_generator_with_context
import logging
import io

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/parse_file/")
async def parse_file(file: UploadFile = File(...)):
    """
    Parse uploaded PRD file (PDF or DOCX) and generate test plans and cases.
    
    Args:
        file: Uploaded file (PDF or DOCX)
        
    Returns:
        Dictionary containing extracted features, test plans, and test cases
    """
    try:
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        filename = file.filename.lower()
        if not (filename.endswith('.pdf') or filename.endswith('.docx')):
            raise HTTPException(
                status_code=400, 
                detail="Invalid file type. Please upload a PDF or DOCX file."
            )
        
        logger.info(f"Processing uploaded file: {file.filename}")
        
        # Read file content
        file_content = await file.read()
        file_stream = io.BytesIO(file_content)
        
        # Parse file to extract text
        text_content = file_parser.parse_file(file_stream, file.filename)
        
        if not text_content or len(text_content.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="File appears to be empty or contains insufficient content"
            )
        
        # Generate complete test suite with RAG context
        result = unified_generator_with_context.generate_complete_test_suite_with_context(
            text_content,
            product_name="Harness"  # Uses Harness SSCA documentation from ChromaDB
        )
        result["source"] = file.filename
        
        logger.info(f"Successfully processed file with RAG context: {file.filename}")
        
        return result
    
    except ValueError as e:
        logger.error(f"File parsing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        logger.error(f"Unexpected error processing file: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
