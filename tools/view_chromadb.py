"""
Simple script to view ChromaDB contents
"""

import logging
from services.doc_context_retriever import get_retriever

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """View ChromaDB contents and test queries."""
    
    print("=" * 80)
    print("ChromaDB Viewer")
    print("=" * 80)
    
    retriever = get_retriever()
    
    # Load existing index
    if not retriever.load_existing_index():
        print("❌ No ChromaDB index found!")
        print("Run: python3 setup_documentation_index.py first")
        return
    
    print("✅ ChromaDB loaded successfully!\n")
    
    # Get collection info
    collection = retriever.vectorstore._collection
    count = collection.count()
    
    print(f"📊 Database Statistics:")
    print(f"   Total chunks: {count}")
    print(f"   Location: {retriever.persist_directory}")
    print()
    
    # Show sample documents
    print("📄 Sample Documents (first 5):")
    print("-" * 80)
    
    results = collection.get(limit=5, include=['documents', 'metadatas'])
    
    for i, (doc, metadata) in enumerate(zip(results['documents'], results['metadatas']), 1):
        source = metadata.get('source_name', 'Unknown')
        url = metadata.get('source', 'N/A')
        
        print(f"\n{i}. Source: {source}")
        print(f"   URL: {url}")
        print(f"   Content Preview: {doc[:200]}...")
        print("-" * 80)
    
    # Interactive query mode
    print("\n🔍 Test Search (Interactive Mode)")
    print("=" * 80)
    
    while True:
        query = input("\nEnter search query (or 'quit' to exit): ").strip()
        
        if query.lower() in ['quit', 'exit', 'q']:
            break
        
        if not query:
            continue
        
        print(f"\nSearching for: '{query}'")
        print("-" * 80)
        
        # Search
        docs = retriever.vectorstore.similarity_search(query, k=3)
        
        if not docs:
            print("No results found.")
            continue
        
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get('source_name', 'Unknown')
            url = doc.metadata.get('source', 'N/A')
            
            print(f"\n{i}. Source: {source}")
            print(f"   URL: {url}")
            print(f"   Content: {doc.page_content[:300]}...")
            print("-" * 80)
    
    print("\n👋 Goodbye!")


if __name__ == "__main__":
    main()
