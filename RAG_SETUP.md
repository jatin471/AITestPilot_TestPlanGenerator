# RAG (Retrieval Augmented Generation) Setup Guide

This guide explains how to enhance test generation with external documentation context from Harness and Traceable.

## Overview

The RAG implementation allows the AI to:
- Access official product documentation during test generation
- Generate more accurate, product-specific test cases
- Include relevant API references and best practices
- Suggest appropriate testing tools from documentation

## Architecture

```
PRD Input → Extract Key Terms → Vector Search (ChromaDB) → Retrieve Relevant Docs → LLM with Context → Test Plan + Cases
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all dependencies including RAG support:
- `chromadb` - Vector database for storing document embeddings
- `langchain-community` - Document loaders and utilities
- `beautifulsoup4` & `lxml` - HTML parsing for web scraping
- Plus all core dependencies for the application

### 2. Index Documentation (One-time Setup)

Run the indexing script to download and index documentation:

```bash
python setup_documentation_index.py
```

This will:
1. Fetch documentation from Harness and Traceable sitemaps
2. Split documents into chunks
3. Generate embeddings using OpenAI
4. Store in ChromaDB vector database (`./chroma_db/`)

**Note:** This process may take 10-30 minutes depending on documentation size and network speed.

### 3. Update Routes to Use Context-Aware Generation

#### Option A: Replace Existing Generator (Recommended)

Update your routes to use the context-aware generator:

```python
# In routes/prd_parser.py
from services import unified_generator_with_context

@router.get("/parse_prd/")
def parse_prd(page_id: str = Query(...)):
    html = confluence_fetcher.fetch_prd_content(page_id)
    text_content = doc_parser.html_to_markdown(html)
    
    # Use context-aware generator
    result = unified_generator_with_context.generate_complete_test_suite_with_context(
        text_content, 
        product_name="Harness"  # or "Traceable" or ""
    )
    return result
```

#### Option B: Add as Optional Feature

Add a query parameter to enable context:

```python
@router.get("/parse_prd/")
def parse_prd(page_id: str = Query(...), use_context: bool = Query(False)):
    html = confluence_fetcher.fetch_prd_content(page_id)
    text_content = doc_parser.html_to_markdown(html)
    
    if use_context:
        result = unified_generator_with_context.generate_complete_test_suite_with_context(
            text_content, product_name="Harness"
        )
    else:
        result = unified_generator.generate_complete_test_suite(text_content)
    
    return result
```

## How It Works

### 1. Document Indexing

```python
# Loads documentation from sitemaps
loader = SitemapLoader(
    web_path="https://developer.harness.io/docs/sitemap.xml"
)
documents = loader.load()

# Splits into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
splits = text_splitter.split_documents(documents)

# Creates embeddings and stores in vector DB
vectorstore = Chroma.from_documents(
    documents=splits,
    embedding=OpenAIEmbeddings()
)
```

### 2. Context Retrieval

```python
# When generating test plan:
# 1. Extract key terms from PRD
query = f"Harness {prd_content[:500]}"

# 2. Search vector DB for relevant docs
docs = vectorstore.similarity_search(query, k=5)

# 3. Format as context
context = "\n---\n".join([doc.page_content for doc in docs])

# 4. Pass to LLM with PRD
llm.invoke({
    "prd_content": prd_content,
    "doc_context": context
})
```

### 3. Enhanced Test Generation

The LLM receives:
- **PRD Content**: Your product requirements
- **Documentation Context**: Relevant sections from Harness/Traceable docs

This results in:
- ✅ Product-specific test cases
- ✅ Accurate API references
- ✅ Appropriate testing tools
- ✅ Best practices from documentation

## Configuration

### Adding More Documentation Sources

Edit `setup_documentation_index.py`:

```python
doc_sources = [
    {
        "name": "Harness",
        "url": "https://developer.harness.io/docs/",
        "type": "sitemap"
    },
    {
        "name": "Traceable",
        "url": "https://docs.traceable.ai/",
        "type": "sitemap"
    },
    {
        "name": "Your Product",
        "url": "https://docs.yourproduct.com/",
        "type": "sitemap"
    }
]
```

### Customizing Chunk Size

In `doc_context_retriever.py`:

```python
self.text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,      # Increase for more context per chunk
    chunk_overlap=200,    # Increase to maintain continuity
)
```

### Adjusting Retrieved Context

In `doc_context_retriever.py`:

```python
def retrieve_relevant_context(self, query: str, k: int = 5):
    # Change k to retrieve more/fewer chunks
    docs = self.vectorstore.similarity_search(query, k=k)
```

## Comparison: RAG vs MCP

| Feature | RAG (Implemented) | MCP |
|---------|------------------|-----|
| **Speed** | Fast (local DB) | Slower (network calls) |
| **Offline** | ✅ Yes | ❌ No |
| **Real-time Updates** | ❌ No (re-index needed) | ✅ Yes |
| **Setup Complexity** | Medium | Low |
| **Cost** | Embedding cost (one-time) | Per-request cost |
| **Best For** | Stable documentation | Frequently updated docs |

## Alternative: MCP Implementation

If you prefer MCP for real-time access:

```python
# Create MCP server for documentation
from mcp import Server

server = Server("docs-server")

@server.resource("harness-docs")
async def get_harness_docs(query: str):
    # Fetch from Harness API or scrape
    return fetch_harness_docs(query)

# Use in test generation
docs = await mcp_client.read_resource("docs-server", "harness-docs", query)
```

## Troubleshooting

### Issue: "No vector store available"
**Solution:** Run `python setup_documentation_index.py` first

### Issue: Indexing takes too long
**Solution:** 
- Reduce documentation sources
- Use specific URLs instead of full sitemaps
- Increase chunk size to reduce total chunks

### Issue: Context not relevant
**Solution:**
- Adjust the query in `get_product_context()`
- Increase `k` parameter to retrieve more chunks
- Improve PRD content quality

### Issue: Out of memory during indexing
**Solution:**
- Process documentation sources one at a time
- Reduce chunk overlap
- Use a smaller embedding model

## Performance Optimization

### 1. Use Persistent Storage
The vector DB is automatically persisted to `./chroma_db/`. No need to re-index on restart.

### 2. Cache Retrieved Context
Add caching for frequently used queries:

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_context(query: str):
    return retriever.retrieve_relevant_context(query)
```

### 3. Batch Processing
For multiple PRDs, batch the context retrieval:

```python
queries = [prd1, prd2, prd3]
contexts = [retriever.retrieve_relevant_context(q) for q in queries]
```

## Maintenance

### Re-indexing Documentation

When documentation updates:

```bash
# Delete existing index
rm -rf ./chroma_db/

# Re-run indexing
python setup_documentation_index.py
```

### Incremental Updates

For frequent updates, implement incremental indexing:

```python
# Add new documents without full re-index
new_docs = load_new_documentation()
vectorstore.add_documents(new_docs)
```

## Next Steps

1. **Run indexing**: `python setup_documentation_index.py`
2. **Update routes**: Use `unified_generator_with_context`
3. **Test**: Generate a test plan and verify context usage
4. **Monitor**: Check logs for context retrieval success
5. **Optimize**: Adjust parameters based on results

## Support

For issues or questions:
- Check logs in `./logs/`
- Review ChromaDB documentation: https://docs.trychroma.com/
- LangChain documentation: https://python.langchain.com/
