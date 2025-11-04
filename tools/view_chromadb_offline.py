"""
View ChromaDB contents WITHOUT making any API calls
Works completely offline once the database is indexed.
"""

import chromadb
from chromadb.config import Settings

def main():
    """View ChromaDB contents offline."""
    
    print("=" * 80)
    print("ChromaDB Offline Viewer")
    print("=" * 80)
    
    try:
        # Load ChromaDB client (no API calls)
        client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(
                anonymized_telemetry=False,
            )
        )
        
        # List collections
        collections = client.list_collections()
        
        if not collections:
            print("❌ No collections found!")
            print("Run: python3 setup_documentation_index.py first")
            return
        
        print(f"\n✅ ChromaDB loaded successfully!")
        print(f"📊 Collections: {len(collections)}")
        print()
        
        # Show each collection
        for collection in collections:
            count = collection.count()
            print(f"Collection: {collection.name}")
            print(f"Total documents: {count}")
            print("-" * 80)
            
            # Get all documents (no API calls needed)
            results = collection.get(
                limit=10,
                include=['documents', 'metadatas']
            )
            
            print(f"\nShowing first 10 documents:\n")
            
            for i, (doc, metadata) in enumerate(zip(results['documents'], results['metadatas']), 1):
                source = metadata.get('source_name', 'Unknown')
                url = metadata.get('source', 'N/A')
                
                print(f"{i}. Source: {source}")
                print(f"   URL: {url}")
                print(f"   Content: {doc[:200]}...")
                print()
            
            print("=" * 80)
            
            # Show source breakdown
            print("\n📈 Documents by Source:")
            sources = {}
            all_results = collection.get(include=['metadatas'])
            
            for metadata in all_results['metadatas']:
                source = metadata.get('source_name', 'Unknown')
                sources[source] = sources.get(source, 0) + 1
            
            for source, count in sources.items():
                print(f"   {source}: {count} chunks")
            
            print()
        
        print("=" * 80)
        print("✅ Viewing complete!")
        print("\nNote: This viewer works offline and doesn't require API access.")
        print("For semantic search, use view_chromadb.py (requires internet).")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nMake sure ChromaDB is indexed first:")
        print("  python3 setup_documentation_index.py")


if __name__ == "__main__":
    main()
