"""
Web-based ChromaDB Viewer using Streamlit
Similar to MongoDB Compass but for ChromaDB

Run with: streamlit run chromadb_web_viewer.py
"""

import streamlit as st
import chromadb
from chromadb.config import Settings
from collections import defaultdict
import pandas as pd

# Page config
st.set_page_config(
    page_title="ChromaDB Viewer",
    page_icon="🗄️",
    layout="wide"
)

@st.cache_resource
def load_chromadb():
    """Load ChromaDB client."""
    client = chromadb.PersistentClient(
        path="./chroma_db",
        settings=Settings(anonymized_telemetry=False)
    )
    return client

def main():
    st.title("🗄️ ChromaDB Viewer")
    st.markdown("*MongoDB Compass-style viewer for your ChromaDB vector database*")
    
    try:
        client = load_chromadb()
        collections = client.list_collections()
        
        if not collections:
            st.error("❌ No collections found in ChromaDB!")
            st.info("Run `python3 setup_documentation_index.py` first to index documentation.")
            return
        
        collection = collections[0]
        total_count = collection.count()
        
        # Sidebar - Collection Info
        with st.sidebar:
            st.header("📊 Database Info")
            st.metric("Collection Name", collection.name)
            st.metric("Total Documents", total_count)
            st.metric("Storage Path", "./chroma_db")
            
            st.divider()
            
            st.header("🔍 Filters")
            search_query = st.text_input("Search in content", "")
            
            # Get all results for filtering
            all_results = collection.get(include=['documents', 'metadatas'])
            
            # Source filter
            sources = list(set(m.get('source_name', 'Unknown') for m in all_results['metadatas']))
            selected_source = st.selectbox("Filter by Source", ["All"] + sources)
            
            # URL filter
            urls = list(set(m.get('source', 'Unknown') for m in all_results['metadatas']))
            selected_url = st.selectbox(
                "Filter by URL", 
                ["All"] + sorted(urls)[:50],  # Limit to 50 for performance
                format_func=lambda x: x.replace('https://developer.harness.io/docs/', '.../')[:60] if x != "All" else x
            )
        
        # Main content tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📄 Documents", "📈 Statistics", "🔍 Search", "📊 Topics"])
        
        # Tab 1: Documents Browser
        with tab1:
            st.header("Document Browser")
            
            # Get all documents (ids are returned by default)
            all_results = collection.get(include=['documents', 'metadatas'])
            
            # Apply filters
            filtered_indices = []
            for i, metadata in enumerate(all_results['metadatas']):
                source_match = (selected_source == "All" or 
                              metadata.get('source_name') == selected_source)
                url_match = (selected_url == "All" or 
                           metadata.get('source') == selected_url)
                
                if source_match and url_match:
                    filtered_indices.append(i)
            
            st.info(f"Showing {len(filtered_indices)} of {total_count} documents")
            
            # Pagination
            items_per_page = 10
            total_pages = (len(filtered_indices) + items_per_page - 1) // items_per_page
            
            col1, col2, col3 = st.columns([1, 3, 1])
            with col2:
                page = st.number_input("Page", 1, max(1, total_pages), 1)
            
            start_idx = (page - 1) * items_per_page
            end_idx = min(start_idx + items_per_page, len(filtered_indices))
            
            # Display documents
            for i in range(start_idx, end_idx):
                idx = filtered_indices[i]
                doc_id = all_results['ids'][idx]
                doc = all_results['documents'][idx]
                metadata = all_results['metadatas'][idx]
                
                with st.expander(f"📄 Document {i+1}: {doc_id[:50]}..."):
                    col1, col2 = st.columns([1, 3])
                    
                    with col1:
                        st.markdown("**Metadata:**")
                        st.write(f"**Source:** {metadata.get('source_name', 'N/A')}")
                        st.write(f"**ID:** `{doc_id}`")
                    
                    with col2:
                        st.markdown("**URL:**")
                        url = metadata.get('source', 'N/A')
                        st.markdown(f"[{url}]({url})")
                    
                    st.markdown("**Content:**")
                    st.text_area(
                        "Document Content",
                        doc,
                        height=200,
                        key=f"doc_{idx}",
                        label_visibility="collapsed"
                    )
        
        # Tab 2: Statistics
        with tab2:
            st.header("Database Statistics")
            
            all_results = collection.get(include=['metadatas'])
            
            # Source breakdown
            st.subheader("📊 Documents by Source")
            source_counts = defaultdict(int)
            for metadata in all_results['metadatas']:
                source = metadata.get('source_name', 'Unknown')
                source_counts[source] += 1
            
            source_df = pd.DataFrame([
                {"Source": k, "Count": v, "Percentage": f"{(v/total_count)*100:.1f}%"}
                for k, v in source_counts.items()
            ])
            st.dataframe(source_df, width='stretch')
            
            # URL breakdown
            st.subheader("📄 Top 20 URLs by Document Count")
            url_counts = defaultdict(int)
            for metadata in all_results['metadatas']:
                url = metadata.get('source', 'Unknown')
                url_counts[url] += 1
            
            sorted_urls = sorted(url_counts.items(), key=lambda x: x[1], reverse=True)[:20]
            url_df = pd.DataFrame([
                {
                    "URL": k.replace('https://developer.harness.io/docs/', '.../'),
                    "Chunks": v
                }
                for k, v in sorted_urls
            ])
            st.dataframe(url_df, width='stretch')
            
            # Topics breakdown
            st.subheader("🏷️ Topics Covered")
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
            
            topic_df = pd.DataFrame([
                {
                    "Topic": k,
                    "Chunks": v,
                    "Percentage": f"{(v/total_count)*100:.1f}%"
                }
                for k, v in sorted(topics.items(), key=lambda x: x[1], reverse=True)
            ])
            st.bar_chart(topic_df.set_index("Topic")["Chunks"])
            st.dataframe(topic_df, width='stretch')
        
        # Tab 3: Semantic Search
        with tab3:
            st.header("🔍 Semantic Search")
            st.markdown("Search using AI-powered semantic similarity")
            
            query = st.text_input("Enter your search query:", placeholder="e.g., How to generate SBOM?")
            num_results = st.slider("Number of results", 1, 20, 5)
            
            if query:
                with st.spinner("Searching..."):
                    try:
                        # Need embeddings for search
                        from langchain_openai import OpenAIEmbeddings
                        from langchain_community.vectorstores import Chroma
                        from utils.config import OPENAI_API_KEY
                        
                        embeddings = OpenAIEmbeddings(
                            model="text-embedding-3-small",
                            openai_api_key=OPENAI_API_KEY
                        )
                        vectorstore = Chroma(
                            persist_directory="./chroma_db",
                            embedding_function=embeddings
                        )
                        
                        results = vectorstore.similarity_search(query, k=num_results)
                        
                        st.success(f"Found {len(results)} relevant documents")
                        
                        for i, doc in enumerate(results, 1):
                            with st.expander(f"Result {i}: {doc.metadata.get('source_name', 'Unknown')}"):
                                st.markdown(f"**Source:** {doc.metadata.get('source_name', 'N/A')}")
                                st.markdown(f"**URL:** [{doc.metadata.get('source', 'N/A')}]({doc.metadata.get('source', '#')})")
                                st.markdown("**Content:**")
                                st.text_area(
                                    "Content",
                                    doc.page_content,
                                    height=200,
                                    key=f"search_{i}",
                                    label_visibility="collapsed"
                                )
                    
                    except Exception as e:
                        st.error(f"Search error: {e}")
                        st.info("Make sure you have internet connection for semantic search.")
        
        # Tab 4: Topic Explorer
        with tab4:
            st.header("📊 Topic Explorer")
            
            all_results = collection.get(include=['documents', 'metadatas'])
            
            # Group by topic
            topic_docs = defaultdict(list)
            for i, metadata in enumerate(all_results['metadatas']):
                url = metadata.get('source', '')
                doc = all_results['documents'][i]
                
                if '/artifact-security/' in url:
                    topic_docs['Artifact Security'].append((url, doc))
                elif '/open-source-management/' in url:
                    topic_docs['Open Source Management'].append((url, doc))
                elif '/manage-risk-and-compliance/' in url:
                    topic_docs['Risk & Compliance'].append((url, doc))
                elif '/dashboards-and-reports/' in url:
                    topic_docs['Dashboards & Reports'].append((url, doc))
                elif '/slsa/' in url:
                    topic_docs['SLSA'].append((url, doc))
            
            selected_topic = st.selectbox("Select Topic", sorted(topic_docs.keys()))
            
            if selected_topic:
                docs = topic_docs[selected_topic]
                st.info(f"{len(docs)} documents in this topic")
                
                # Show sample
                for i, (url, doc) in enumerate(docs[:5]):
                    with st.expander(f"Sample {i+1}"):
                        st.markdown(f"**URL:** [{url}]({url})")
                        st.text_area("Content", doc[:500] + "...", height=150, key=f"topic_{i}")
    
    except Exception as e:
        st.error(f"Error loading ChromaDB: {e}")
        st.exception(e)

if __name__ == "__main__":
    main()
