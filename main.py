from fastapi import FastAPI
from routes import prd_parser, file_upload
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

app = FastAPI(title="AI Test Pilot - Test Plan Generator")
app.include_router(prd_parser.router, prefix="/prd")
app.include_router(file_upload.router, prefix="/file")

@app.get("/")
def root():
    return {
        "message": "AI Test Pilot - Test Plan Generator API",
        "endpoints": {
            "parse_prd": "/prd/parse_prd/?page_id=<confluence_page_id>",
            "parse_file": "/file/parse_file/ (POST with file upload)"
        }
    }
