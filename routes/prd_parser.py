from fastapi import APIRouter, Query, HTTPException
from services import confluence_fetcher, doc_parser, unified_generator_with_context
from services.chroma_module_manager import get_module_manager, HarnessModule
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/parse_prd/")
def parse_prd(page_id: str = Query(...), module: str = Query(...)):
    """Parse PRD from Confluence and generate test suite with module-specific RAG context."""
    logger.info(f"Processing Confluence page: {page_id} for module: {module}")
    
    try:
        # Validate module
        if module not in [m.name for m in HarnessModule]:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid module: {module}. Available modules: {[m.name for m in HarnessModule]}"
            )
        
        # Get module enum
        harness_module = HarnessModule[module]
        
        # Fetch and parse content
        html = confluence_fetcher.fetch_prd_content(page_id)
        text_content = doc_parser.html_to_markdown(html)
        
        # Generate complete test suite with module-specific RAG context
        result = unified_generator_with_context.generate_complete_test_suite_with_module_context(
            text_content,
            harness_module=harness_module,
            confluence_id=page_id
        )
        
        logger.info(f"PRD processing complete with {harness_module.value} context")
        return result
        
    except Exception as e:
        logger.error(f"Error processing PRD: {e}")
        raise HTTPException(status_code=500, detail=str(e))
