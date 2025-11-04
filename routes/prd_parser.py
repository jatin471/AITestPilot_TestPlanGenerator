from fastapi import APIRouter, Query
from services import confluence_fetcher, doc_parser, unified_generator_with_context
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/parse_prd/")
def parse_prd(page_id: str = Query(...)):
    """Parse PRD from Confluence and generate test suite with RAG-enhanced context."""
    logger.info(f"Processing Confluence page: {page_id}")
    
    # Fetch and parse content
    html = confluence_fetcher.fetch_prd_content(page_id)
    text_content = doc_parser.html_to_markdown(html)
    
    # Generate complete test suite with RAG context
    result = unified_generator_with_context.generate_complete_test_suite_with_context(
        text_content,
        product_name="Harness"  # Uses Harness SSCA documentation from ChromaDB
    )
    
    logger.info("PRD processing complete with RAG context")
    return result
