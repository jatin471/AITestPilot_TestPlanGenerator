# AI Test Pilot - Test Plan Generator

## Overview
AI Test Pilot is an automated tool that generates test plans and test cases from Product Requirement Documents (PRDs). It uses AI to extract features from Confluence-based PRDs and creates comprehensive test plans and cases to streamline the QA process.

## Features
- **Multiple Input Sources:**
  - Fetch PRDs directly from Confluence using page IDs
  - Upload PRD documents (PDF and DOCX formats)
- **Module-Based Context Retrieval:**
  - Separate ChromaDB collections for each Harness SCS module (16 modules total)
  - Module-specific documentation context for enhanced test generation
  - UI dropdown for selecting target Harness SCS module
- Parse and extract features from PRD documents
- AI-powered generation of test plans based on identified features and module-specific context
- AI-powered generation of detailed test cases with module-specific terminology
- Interactive Streamlit UI for reviewing and managing test outputs
- Export functionality for test plans and cases (CSV format)
- LangSmith integration for tracking metrics and performance
- Module management tools for indexing and searching documentation

## Getting Started

### Prerequisites
- Python 3.8+
- OpenAI API key
- Confluence API credentials
- (Optional) LangSmith API key for tracing
- Internet connection for indexing Harness module documentation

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

1. **First-time setup: Index module documentation**
```bash
# Index a specific module
python setup_module_documentation_index.py --module CI

# Or index all modules (recommended)
python setup_module_documentation_index.py --all

# Check indexing status
python setup_module_documentation_index.py --list
```

2. **Start the FastAPI backend:**
```bash
uvicorn main:app --reload --port 8000
```

3. **In a new terminal, start the Streamlit UI:**
```bash
streamlit run streamlit_ui.py
```

4. **Open your browser to `http://localhost:8501`

## Usage

### Module Selection
1. **Select Harness Module:** Choose the appropriate Harness module from the dropdown (CI, CD, Feature Flags, etc.)
2. The system will use module-specific documentation for enhanced context

### Option 1: Confluence Page
1. Select a Harness module from the dropdown
2. Select the "Confluence Page" tab
3. Enter a Confluence Page ID in the input field
4. Click "Generate from Confluence"
5. Review the extracted features, test plans, and test cases with module-specific context
6. Export results as CSV files

### Option 2: File Upload
1. Select a Harness module from the dropdown
2. Select the "Upload File" tab
3. Upload a PDF or DOCX file containing your PRD
4. Click "Generate from File"
5. Review the extracted features, test plans, and test cases with module-specific context
6. Export results as CSV files

### Module Management
- **View module status:** `streamlit run tools/module_chromadb_manager.py`
- **Demo the system:** `python demo_module_system.py`

## Architecture
- **FastAPI backend** with PRD parsing endpoints
- **Streamlit frontend** for user interaction with module selection
- **ChromaDB Module Manager** for module-specific documentation storage
- **LangChain** for AI orchestration
- **Module-specific RAG** for enhanced context retrieval
- **LangSmith** for observability (optional)

### Harness SCS (Software Delivery Platform) Modules Supported

**Core Platform Modules:**
- Continuous Delivery & GitOps
- Continuous Integration
- Internal Developer Portal
- Infrastructure as Code Management
- Database DevOps
- Artifact Registry
- Cloud Development Environments

**Feature & Testing Modules:**
- Feature Management & Experimentation
- Chaos Engineering
- AI Test Automation
- AI SRE

**Security Modules:**
- Application & API Security Posture
- Application & API Runtime Protection
- Application & API Security Testing
- Security Testing Orchestration
- Supply Chain Security

## API Endpoints

- `GET /` - API information
- `GET /prd/parse_prd/?page_id=<id>&module=<module_name>` - Parse PRD from Confluence with module-specific context
- `POST /file/parse_file/` - Upload and parse PRD file (PDF/DOCX) with module parameter in form data

### Module Parameter
The `module` parameter should be one of: 

**Core Platform:** `CD_GITOPS`, `CI`, `IDP`, `IACM`, `DATABASE_DEVOPS`, `ARTIFACT_REGISTRY`, `CLOUD_DEV_ENVIRONMENTS`

**Feature & Testing:** `FEATURE_MANAGEMENT`, `CHAOS_ENGINEERING`, `AI_TEST_AUTOMATION`, `AI_SRE`

**Security:** `APP_API_SECURITY_POSTURE`, `APP_API_RUNTIME_PROTECTION`, `APP_API_SECURITY_TESTING`, `SECURITY_TESTING_ORCHESTRATION`, `SUPPLY_CHAIN_SECURITY`

## Docker Support

Build and run with Docker Compose:
```bash
docker-compose up --build
```

## Module Documentation Management

### Available Commands
```bash
# List all modules and their status
python setup_module_documentation_index.py --list

# Index specific module
python setup_module_documentation_index.py --module CI

# Index all modules
python setup_module_documentation_index.py --all

# Launch module management UI
streamlit run tools/module_chromadb_manager.py

# Demo the module system
python demo_module_system.py
```

### Module Storage Structure
```
chroma_db/
├── harness_cd_gitops/              # CD & GitOps collection
├── harness_ci/                     # CI collection
├── harness_idp/                    # Internal Developer Portal
├── harness_iacm/                   # Infrastructure as Code Management
├── harness_database_devops/        # Database DevOps
├── harness_artifact_registry/      # Artifact Registry
├── harness_cloud_dev_environments/ # Cloud Development Environments
├── harness_feature_management/     # Feature Management & Experimentation
├── harness_chaos_engineering/      # Chaos Engineering
├── harness_ai_test_automation/     # AI Test Automation
├── harness_ai_sre/                 # AI SRE
├── harness_app_api_security_posture/      # App & API Security Posture
├── harness_app_api_runtime_protection/    # App & API Runtime Protection
├── harness_app_api_security_testing/      # App & API Security Testing
├── harness_security_testing_orchestration/ # Security Testing Orchestration
└── harness_supply_chain_security/         # Supply Chain Security
```

## License
MIT
