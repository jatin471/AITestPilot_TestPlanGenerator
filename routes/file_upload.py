from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from services import file_parser, unified_generator_with_context
from services.chroma_module_manager import get_module_manager, HarnessModule
from typing import List
import logging
import io

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/parse_file/")
async def parse_file(file: UploadFile = File(...), module: str = Form(...)):
    """
    Parse uploaded PRD file (PDF or DOCX) and generate test plans and cases with module-specific context.
    
    Args:
        file: Uploaded file (PDF or DOCX)
        module: Harness module name for context-specific generation
        
    Returns:
        Dictionary containing extracted features, test plans, and test cases
    """
    try:
        # Validate module
        if module not in [m.name for m in HarnessModule]:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid module: {module}. Available modules: {[m.name for m in HarnessModule]}"
            )
        
        # Validate file type
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        filename = file.filename.lower()
        if not (filename.endswith('.pdf') or filename.endswith('.docx')):
            raise HTTPException(
                status_code=400, 
                detail="Invalid file type. Please upload a PDF or DOCX file."
            )
        
        # Get module enum
        harness_module = HarnessModule[module]
        
        logger.info(f"Processing uploaded file: {file.filename} for module: {harness_module.value}")
        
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
        
        # Generate complete test suite with module-specific RAG context
        result = unified_generator_with_context.generate_complete_test_suite_with_module_context(
            text_content,
            harness_module=harness_module
        )
        result["source"] = file.filename
        result["module"] = harness_module.value
        
        logger.info(f"Successfully processed file with {harness_module.value} context: {file.filename}")
        
        return result
    
    except ValueError as e:
        logger.error(f"File parsing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except HTTPException:
        raise
    
    except Exception as e:
        logger.error(f"Unexpected error processing file: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.post("/parse_multiple_files/")
async def parse_multiple_files(files: List[UploadFile] = File(...), module: str = Form(...)):
    """
    Parse multiple uploaded PRD files (PDF or DOCX) and generate combined test plans and cases with module-specific context.
    
    Args:
        files: List of uploaded files (PDF or DOCX)
        module: Harness module name for context-specific generation
        
    Returns:
        Dictionary containing combined extracted features, test plans, and test cases from all files
    """
    try:
        # Validate module
        if module not in [m.name for m in HarnessModule]:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid module: {module}. Available modules: {[m.name for m in HarnessModule]}"
            )
        
        if not files or len(files) == 0:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Get module enum
        harness_module = HarnessModule[module]
        
        logger.info(f"Processing {len(files)} uploaded files for module: {harness_module.value}")
        
        combined_text_content = []
        file_names = []
        
        # Process each file
        for file in files:
            # Validate file type
            if not file.filename:
                logger.warning("Skipping file with no filename")
                continue
            
            filename = file.filename.lower()
            if not (filename.endswith('.pdf') or filename.endswith('.docx')):
                logger.warning(f"Skipping invalid file type: {file.filename}")
                continue
            
            logger.info(f"Processing file: {file.filename}")
            
            # Read file content
            file_content = await file.read()
            file_stream = io.BytesIO(file_content)
            
            # Parse file to extract text
            text_content = file_parser.parse_file(file_stream, file.filename)
            
            if text_content and len(text_content.strip()) >= 50:
                combined_text_content.append(text_content)
                file_names.append(file.filename)
            else:
                logger.warning(f"Skipping file with insufficient content: {file.filename}")
        
        if not combined_text_content:
            raise HTTPException(
                status_code=400,
                detail="No valid files with sufficient content found"
            )
        
        # Combine all text content with separators
        combined_text = "\n\n--- Document Separator ---\n\n".join(combined_text_content)
        
        # Generate complete test suite with module-specific RAG context
        result = unified_generator_with_context.generate_complete_test_suite_with_module_context(
            combined_text,
            harness_module=harness_module
        )
        result["source"] = ", ".join(file_names)
        result["module"] = harness_module.value
        result["file_count"] = len(file_names)
        
        logger.info(f"Successfully processed {len(file_names)} files with {harness_module.value} context")
        
        return result
    
    except ValueError as e:
        logger.error(f"File parsing error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except HTTPException:
        raise
    
    except Exception as e:
        logger.error(f"Unexpected error processing files: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")
