from fastapi import APIRouter, Query, HTTPException
from services import confluence_fetcher, doc_parser, unified_generator_with_context
from services.chroma_module_manager import get_module_manager, HarnessModule
from typing import List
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

@router.get("/parse_multiple_prds/")
def parse_multiple_prds(page_ids: str = Query(...), module: str = Query(...)):
    """
    Parse multiple PRDs from Confluence and generate combined test suite with module-specific RAG context.
    
    Args:
        page_ids: Comma-separated list of Confluence page IDs
        module: Harness module name for context-specific generation
        
    Returns:
        Dictionary containing combined features, test plans, and test cases from all pages
    """
    logger.info(f"Processing multiple Confluence pages for module: {module}")
    
    try:
        # Validate module
        if module not in [m.name for m in HarnessModule]:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid module: {module}. Available modules: {[m.name for m in HarnessModule]}"
            )
        
        # Parse page IDs
        page_id_list = [pid.strip() for pid in page_ids.split(',') if pid.strip()]
        
        if not page_id_list:
            raise HTTPException(status_code=400, detail="No valid page IDs provided")
        
        # Get module enum
        harness_module = HarnessModule[module]
        
        logger.info(f"Processing {len(page_id_list)} Confluence pages: {page_id_list}")
        
        combined_text_content = []
        processed_page_ids = []
        
        # Fetch and parse each page
        for page_id in page_id_list:
            try:
                logger.info(f"Fetching Confluence page: {page_id}")
                html = confluence_fetcher.fetch_prd_content(page_id)
                text_content = doc_parser.html_to_markdown(html)
                
                if text_content and len(text_content.strip()) >= 50:
                    combined_text_content.append(text_content)
                    processed_page_ids.append(page_id)
                else:
                    logger.warning(f"Skipping page with insufficient content: {page_id}")
            except Exception as e:
                logger.error(f"Error processing page {page_id}: {e}")
                continue
        
        if not combined_text_content:
            raise HTTPException(
                status_code=400,
                detail="No valid pages with sufficient content found"
            )
        
        # Combine all text content with separators
        combined_text = "\n\n--- Page Separator ---\n\n".join(combined_text_content)
        
        # Generate complete test suite with module-specific RAG context
        result = unified_generator_with_context.generate_complete_test_suite_with_module_context(
            combined_text,
            harness_module=harness_module,
            confluence_id=", ".join(processed_page_ids)
        )
        result["page_count"] = len(processed_page_ids)
        
        logger.info(f"PRD processing complete for {len(processed_page_ids)} pages with {harness_module.value} context")
        return result
        
    except HTTPException:
        raise
        
    except Exception as e:
        logger.error(f"Error processing multiple PRDs: {e}")
        raise HTTPException(status_code=500, detail=str(e))
