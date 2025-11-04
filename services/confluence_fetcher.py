import requests
import os
import logging

logger = logging.getLogger(__name__)

CONFLUENCE_API_BASE = "https://harness.atlassian.net/wiki/rest/api"

def fetch_prd_content(page_id: str) -> str:
    email = os.getenv("CONFLUENCE_EMAIL")
    token = os.getenv("CONFLUENCE_API_TOKEN")
    
    if not email or not token:
        error_msg = f"Missing Confluence credentials. Email: {'set' if email else 'NOT SET'}, Token: {'set' if token else 'NOT SET'}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    url = f"{CONFLUENCE_API_BASE}/content/{page_id}?expand=body.storage"
    logger.info(f"Fetching Confluence page: {page_id}")
    
    try:
        response = requests.get(url, auth=(email, token))
        response.raise_for_status()
        content = response.json()["body"]["storage"]["value"]
        return content  # HTML
    except requests.exceptions.HTTPError as e:
        logger.error(f"Confluence API error: {e}. Status code: {response.status_code}")
        raise
