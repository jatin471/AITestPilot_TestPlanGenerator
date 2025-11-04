"""
Detailed ChromaDB viewer with better visualization
Shows comprehensive information about stored documentation
"""

import chromadb
from chromadb.config import Settings
from collections import defaultdict

def main():
    """View ChromaDB contents with detailed breakdown."""
    
    print("=" * 80)
    print("ChromaDB Detailed Viewer")
    print("=" * 80)
    print()
    
    try:
        # Load ChromaDB client
        client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(
                anonymized_telemetry=False,
            )
        )
        
        # Get collection
        collections = client.list_collections()
        
        if not collections:
            print("❌ No collections found!")
            return
        
        collection = collections[0]
        total_count = collection.count()
        
        print(f"✅ Collection: {collection.name}")
        print(f"📊 Total chunks: {total_count}")
        print()
        print("=" * 80)
        
        # Get all documents
        all_results = collection.get(include=['documents', 'metadatas'])
        
        # Analyze by source
        print("\n📈 BREAKDOWN BY SOURCE:")
        print("-" * 80)
        source_counts = defaultdict(int)
        for metadata in all_results['metadatas']:
            source = metadata.get('source_name', 'Unknown')
            source_counts[source] += 1
        
        for source, count in sorted(source_counts.items()):
            percentage = (count / total_count) * 100
            print(f"   {source}: {count} chunks ({percentage:.1f}%)")
        
        # Analyze by URL
        print("\n📄 BREAKDOWN BY URL:")
        print("-" * 80)
        url_counts = defaultdict(int)
        for metadata in all_results['metadatas']:
            url = metadata.get('source', 'Unknown')
            url_counts[url] += 1
        
        # Show top 20 URLs by chunk count
        sorted_urls = sorted(url_counts.items(), key=lambda x: x[1], reverse=True)
        print(f"\nTop 20 URLs (out of {len(url_counts)} total):\n")
        for i, (url, count) in enumerate(sorted_urls[:20], 1):
            # Shorten URL for display
            display_url = url.replace('https://developer.harness.io/docs/', '.../')
            if len(display_url) > 70:
                display_url = display_url[:67] + "..."
            print(f"{i:2}. [{count:3} chunks] {display_url}")
        
        # Show sample content from different sections
        print("\n" + "=" * 80)
        print("📖 SAMPLE CONTENT FROM DIFFERENT SECTIONS:")
        print("=" * 80)
        
        # Get unique URLs
        unique_urls = list(set(metadata.get('source', '') for metadata in all_results['metadatas']))
        
        # Show samples from first 5 unique URLs
        shown = 0
        for url in unique_urls[:5]:
            # Find first chunk from this URL
            for i, metadata in enumerate(all_results['metadatas']):
                if metadata.get('source') == url and shown < 5:
                    doc = all_results['documents'][i]
                    source = metadata.get('source_name', 'Unknown')
                    
                    print(f"\n{shown + 1}. Source: {source}")
                    print(f"   URL: {url}")
                    print(f"   Content Preview:")
                    print(f"   {doc[:400]}...")
                    print("-" * 80)
                    shown += 1
                    break
        
        # Show topics covered
        print("\n" + "=" * 80)
        print("🏷️  TOPICS COVERED (based on URLs):")
        print("=" * 80)
        
        topics = defaultdict(int)
        for url in url_counts.keys():
            if '/artifact-security/' in url:
                topics['Artifact Security'] += url_counts[url]
            elif '/open-source-management/' in url:
                topics['Open Source Management'] += url_counts[url]
            elif '/manage-risk-and-compliance/' in url:
                topics['Risk & Compliance'] += url_counts[url]
            elif '/dashboards-and-reports/' in url:
                topics['Dashboards & Reports'] += url_counts[url]
            elif '/slsa/' in url:
                topics['SLSA'] += url_counts[url]
            elif '/get-started/' in url:
                topics['Getting Started'] += url_counts[url]
            elif '/how-to-guides/' in url:
                topics['How-To Guides'] += url_counts[url]
            elif '/remediation-tracker/' in url:
                topics['Remediation Tracker'] += url_counts[url]
        
        for topic, count in sorted(topics.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total_count) * 100
            bar = '█' * int(percentage / 2)
            print(f"   {topic:30} {count:4} chunks ({percentage:5.1f}%) {bar}")
        
        # Summary
        print("\n" + "=" * 80)
        print("✅ SUMMARY:")
        print("=" * 80)
        print(f"   Total Documentation Chunks: {total_count}")
        print(f"   Unique URLs: {len(url_counts)}")
        print(f"   Average chunks per URL: {total_count / len(url_counts):.1f}")
        print(f"   Storage Location: ./chroma_db")
        print()
        print("💡 This documentation is now available for context-aware test generation!")
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
