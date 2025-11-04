# RAG Implementation Guide - Current Status & Usage

## 📊 Current Status: RAG is CONFIGURED but NOT ACTIVE

Your project has RAG/ChromaDB configured but it's **not currently being used** in the API routes. Here's the complete picture:

---

## 🗂️ File Structure

```
AITestPilot_TestPlanGenerator/
├── services/
│   ├── doc_context_retriever.py          ✅ RAG retriever (configured)
│   ├── unified_generator.py              ✅ Standard generator (CURRENTLY USED)
│   └── unified_generator_with_context.py ✅ RAG-enabled generator (NOT USED YET)
├── routes/
│   ├── prd_parser.py                     ⚠️  Uses standard generator
│   └── file_upload.py                    ⚠️  Uses standard generator
├── chroma_db/                            ✅ Vector database (707 chunks indexed)
├── setup_documentation_index.py          ✅ Indexing script
└── RAG_SETUP.md                          ✅ Setup documentation
```

---

## 📍 Where RAG is Configured

### 1. **Vector Database (ChromaDB)**
**Location:** `./chroma_db/`

**Status:** ✅ **INDEXED** with 707 chunks
- 70 Harness SSCA documentation pages
- Topics: SBOM, SLSA, Artifact Security, Compliance, etc.

**View contents:**
```bash
python3 view_chromadb_detailed.py
```

### 2. **RAG Retriever Service**
**File:** `services/doc_context_retriever.py`

**What it does:**
- Loads ChromaDB vector store
- Retrieves relevant documentation based on PRD content
- Provides context to LLM

**Key functions:**
```python
class DocContextRetriever:
    def load_existing_index()           # Loads ChromaDB
    def retrieve_relevant_context()     # Searches for relevant docs
    def get_product_context()           # Gets context for specific product
```

### 3. **Context-Aware Generator**
**File:** `services/unified_generator_with_context.py`

**What it does:**
- Extends the standard generator
- Retrieves documentation context before generating tests
- Passes context to LLM for more accurate test generation

**Key function:**
```python
def generate_complete_test_suite_with_context(
    prd_content: str,
    product_name: str = "Harness"
):
    # 1. Get relevant documentation
    context = retriever.get_product_context(prd_content, product_name)
    
    # 2. Generate tests with context
    # LLM receives both PRD + documentation context
```

---

## ⚠️ Where RAG is NOT Being Used (Yet)

### Current Routes (Standard Generator)

#### **Route 1: Confluence PRD Parser**
**File:** `routes/prd_parser.py`

```python
# Line 2: Currently imports standard generator
from services import confluence_fetcher, doc_parser, unified_generator

# Line 18: Uses standard generator (NO RAG)
result = unified_generator.generate_complete_test_suite(text_content)
```

#### **Route 2: File Upload**
**File:** `routes/file_upload.py`

```python
# Line 2: Currently imports standard generator
from services import file_parser, unified_generator

# Line 49: Uses standard generator (NO RAG)
result = unified_generator.generate_complete_test_suite(text_content)
```

---

## 🔧 How to Activate RAG

You have **3 options** to enable RAG:

### **Option 1: Replace Standard Generator (Recommended)**

Make RAG the default for all test generation:

```python
# In routes/prd_parser.py
from services import confluence_fetcher, doc_parser, unified_generator_with_context

@router.get("/parse_prd/")
def parse_prd(page_id: str = Query(...)):
    html = confluence_fetcher.fetch_prd_content(page_id)
    text_content = doc_parser.html_to_markdown(html)
    
    # Use RAG-enabled generator
    result = unified_generator_with_context.generate_complete_test_suite_with_context(
        text_content,
        product_name="Harness"  # or detect from PRD
    )
    
    return result
```

Do the same in `routes/file_upload.py`.

---

### **Option 2: Add Optional Parameter**

Let users choose whether to use RAG:

```python
# In routes/prd_parser.py
from services import confluence_fetcher, doc_parser, unified_generator, unified_generator_with_context

@router.get("/parse_prd/")
def parse_prd(
    page_id: str = Query(...),
    use_rag: bool = Query(False, description="Use RAG for context-aware generation")
):
    html = confluence_fetcher.fetch_prd_content(page_id)
    text_content = doc_parser.html_to_markdown(html)
    
    if use_rag:
        result = unified_generator_with_context.generate_complete_test_suite_with_context(
            text_content,
            product_name="Harness"
        )
    else:
        result = unified_generator.generate_complete_test_suite(text_content)
    
    return result
```

**Usage:**
- Without RAG: `GET /parse_prd/?page_id=123`
- With RAG: `GET /parse_prd/?page_id=123&use_rag=true`

---

### **Option 3: Create Separate RAG Endpoint**

Keep both options available:

```python
# In routes/prd_parser.py
from services import unified_generator_with_context

@router.get("/parse_prd_with_context/")
def parse_prd_with_context(page_id: str = Query(...)):
    """Parse PRD with RAG-enhanced context from documentation."""
    html = confluence_fetcher.fetch_prd_content(page_id)
    text_content = doc_parser.html_to_markdown(html)
    
    result = unified_generator_with_context.generate_complete_test_suite_with_context(
        text_content,
        product_name="Harness"
    )
    
    return result
```

**Endpoints:**
- Standard: `GET /parse_prd/?page_id=123`
- With RAG: `GET /parse_prd_with_context/?page_id=123`

---

## 🔍 How to Verify RAG is Working

### 1. **Check if ChromaDB is loaded**

Add logging to see if context is retrieved:

```python
# In unified_generator_with_context.py
logger.info(f"Retrieved context length: {len(context)} characters")
logger.info(f"Context preview: {context[:200]}...")
```

### 2. **Compare outputs**

Generate test plan with and without RAG:

```bash
# Without RAG
curl "http://localhost:8000/parse_prd/?page_id=123"

# With RAG (after implementing Option 2)
curl "http://localhost:8000/parse_prd/?page_id=123&use_rag=true"
```

**Expected differences with RAG:**
- More specific Harness terminology
- References to actual Harness features (SBOM, SLSA, etc.)
- Accurate API/CLI commands
- Better alignment with Harness best practices

### 3. **Check logs**

Look for these log messages:

```
INFO - Loading existing vector store...
INFO - Vector store loaded successfully
INFO - Retrieving product context for: Harness
INFO - Retrieved 5 relevant documentation chunks
```

---

## 📊 Current vs RAG-Enhanced Flow

### **Current Flow (No RAG)**
```
PRD Input → LLM (GPT-4) → Test Plan + Cases
```

### **RAG-Enhanced Flow**
```
PRD Input → Extract Keywords → Search ChromaDB → Retrieve Docs → LLM (GPT-4 + Context) → Test Plan + Cases
```

---

## 🎯 Quick Start: Enable RAG Now

### Step 1: Update `prd_parser.py`

```bash
# Open the file
nano routes/prd_parser.py
```

Replace line 2:
```python
# OLD
from services import confluence_fetcher, doc_parser, unified_generator

# NEW
from services import confluence_fetcher, doc_parser, unified_generator_with_context
```

Replace line 18:
```python
# OLD
result = unified_generator.generate_complete_test_suite(text_content)

# NEW
result = unified_generator_with_context.generate_complete_test_suite_with_context(
    text_content,
    product_name="Harness"
)
```

### Step 2: Update `file_upload.py`

Same changes as above.

### Step 3: Restart the server

```bash
# Stop current server (Ctrl+C)
# Start again
uvicorn main:app --reload
```

### Step 4: Test

```bash
# Test with a PRD
curl "http://localhost:8000/parse_prd/?page_id=YOUR_PAGE_ID"
```

Check the logs for RAG activity!

---

## 🔍 Debugging RAG

### Check if ChromaDB is accessible

```python
python3 -c "
from services.doc_context_retriever import get_retriever
retriever = get_retriever()
if retriever.load_existing_index():
    print('✅ ChromaDB loaded successfully')
    print(f'Collection count: {retriever.vectorstore._collection.count()}')
else:
    print('❌ ChromaDB not found')
"
```

### Test context retrieval

```python
python3 -c "
from services.doc_context_retriever import get_retriever
retriever = get_retriever()
retriever.load_existing_index()
context = retriever.get_product_context('SBOM generation for containers', 'Harness')
print(f'Retrieved context length: {len(context)}')
print(f'Preview: {context[:500]}')
"
```

---

## 📝 Summary

| Component | Status | Location |
|-----------|--------|----------|
| ChromaDB | ✅ Indexed (707 chunks) | `./chroma_db/` |
| RAG Retriever | ✅ Configured | `services/doc_context_retriever.py` |
| Context Generator | ✅ Ready | `services/unified_generator_with_context.py` |
| API Routes | ⚠️ Not using RAG | `routes/*.py` |

**Next Step:** Update the routes to use `unified_generator_with_context` instead of `unified_generator`.

---

## 🤔 Need Help?

Run these commands to explore:

```bash
# View ChromaDB contents
python3 view_chromadb_detailed.py

# View in web UI
streamlit run chromadb_web_viewer.py

# Test RAG retrieval
python3 -c "from services.doc_context_retriever import get_retriever; r = get_retriever(); r.load_existing_index(); print(r.retrieve_relevant_context('SBOM', k=3))"
```
