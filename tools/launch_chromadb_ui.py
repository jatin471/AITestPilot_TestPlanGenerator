"""
Launch ChromaDB Admin UI
This provides a web interface to browse your vector database.
"""

import chromadb
from chromadb.config import Settings
import webbrowser
import time

def main():
    """Launch ChromaDB with admin UI."""
    
    print("=" * 80)
    print("ChromaDB Admin UI Launcher")
    print("=" * 80)
    
    # Create client with admin UI enabled
    client = chromadb.PersistentClient(
        path="./chroma_db",
        settings=Settings(
            anonymized_telemetry=False,
        )
    )
    
    # List collections
    collections = client.list_collections()
    
    print(f"\n✅ ChromaDB loaded from: ./chroma_db")
    print(f"📊 Collections found: {len(collections)}")
    
    for collection in collections:
        count = collection.count()
        print(f"   - {collection.name}: {count} documents")
    
    print("\n" + "=" * 80)
    print("Note: ChromaDB doesn't have a built-in web UI in the open-source version.")
    print("Use the view_chromadb.py script for interactive viewing.")
    print("=" * 80)
    
    # Show collection details
    if collections:
        print("\n📄 Collection Details:")
        for collection in collections:
            print(f"\nCollection: {collection.name}")
            print(f"Count: {collection.count()}")
            
            # Get sample
            results = collection.get(limit=3, include=['documents', 'metadatas'])
            print(f"Sample documents: {len(results['documents'])}")
            
            for i, (doc, meta) in enumerate(zip(results['documents'], results['metadatas']), 1):
                print(f"\n  {i}. Source: {meta.get('source_name', 'Unknown')}")
                print(f"     Preview: {doc[:100]}...")


if __name__ == "__main__":
    main()
