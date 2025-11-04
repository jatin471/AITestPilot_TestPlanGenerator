# AI Test Pilot - Test Plan Generator

## Overview
AI Test Pilot is an automated tool that generates test plans and test cases from Product Requirement Documents (PRDs). It uses AI to extract features from Confluence-based PRDs and creates comprehensive test plans and cases to streamline the QA process.

## Features
- **Multiple Input Sources:**
  - Fetch PRDs directly from Confluence using page IDs
  - Upload PRD documents (PDF and DOCX formats)
- Parse and extract features from PRD documents
- AI-powered generation of test plans based on identified features
- AI-powered generation of detailed test cases
- Interactive Streamlit UI for reviewing and managing test outputs
- Export functionality for test plans and cases (CSV format)
- LangSmith integration for tracking metrics and performance

## Getting Started

### Prerequisites
- Python 3.8+
- OpenAI API key
- Confluence API credentials
- (Optional) LangSmith API key for tracing

### Installation

1. Navigate to the project directory:
```bash
cd ~/Desktop/AITestPilot_TestPlanGenerator
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

### Running the Application

1. Start the FastAPI backend:
```bash
uvicorn main:app --reload --port 8000
```

2. In a new terminal, start the Streamlit UI:
```bash
streamlit run streamlit_ui.py
```

3. Open your browser to `http://localhost:8501`

## Usage

### Option 1: Confluence Page
1. Select the "Confluence Page" tab
2. Enter a Confluence Page ID in the input field
3. Click "Generate from Confluence"
4. Review the extracted features, test plans, and test cases
5. Export results as CSV files

### Option 2: File Upload
1. Select the "Upload File" tab
2. Upload a PDF or DOCX file containing your PRD
3. Click "Generate from File"
4. Review the extracted features, test plans, and test cases
5. Export results as CSV files

## Architecture
- FastAPI backend with PRD parsing endpoint
- Streamlit frontend for user interaction
- LangChain for AI orchestration
- LangSmith for observability (optional)

## API Endpoints

- `GET /` - API information
- `GET /prd/parse_prd/?page_id=<id>` - Parse PRD from Confluence and generate test plans
- `POST /file/parse_file/` - Upload and parse PRD file (PDF/DOCX) and generate test plans

## Docker Support

Build and run with Docker Compose:
```bash
docker-compose up --build
```

## License
MIT
# AITestPilot_TestPlanGenerator
