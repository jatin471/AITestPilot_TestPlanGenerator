"""
Module ChromaDB Manager Tool
Provides utilities to manage and view module-specific ChromaDB collections.
"""

import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.chroma_module_manager import get_module_manager, HarnessModule
import pandas as pd

st.set_page_config(page_title="Module ChromaDB Manager", layout="wide")

st.title("🗃️ Harness Module ChromaDB Manager")
st.markdown("Manage and view module-specific ChromaDB collections for Harness modules.")

# Initialize module manager
try:
    manager = get_module_manager()
    available_modules = manager.get_available_modules()
    indexed_modules = manager.get_indexed_modules()
except Exception as e:
    st.error(f"Error initializing module manager: {e}")
    st.stop()

# Sidebar for navigation
st.sidebar.header("Navigation")
page = st.sidebar.selectbox("Select Page", ["Overview", "Module Details", "Search Across Modules"])

if page == "Overview":
    st.header("📊 Module Overview")
    
    # Create overview dataframe
    overview_data = []
    for module in available_modules:
        module_name = module["name"]
        display_name = module["display_name"]
        
        # Check if indexed
        is_indexed = any(idx["name"] == module_name for idx in indexed_modules)
        
        if is_indexed:
            try:
                module_enum = HarnessModule[module_name]
                stats = manager.get_module_stats(module_enum)
                doc_count = stats.get("documents", 0)
                status = "✅ Indexed"
            except:
                doc_count = 0
                status = "⚠️ Error"
        else:
            doc_count = 0
            status = "❌ Not Indexed"
        
        overview_data.append({
            "Module": display_name,
            "Key": module_name,
            "Status": status,
            "Documents": doc_count
        })
    
    df = pd.DataFrame(overview_data)
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Modules", len(available_modules))
    with col2:
        st.metric("Indexed Modules", len(indexed_modules))
    with col3:
        total_docs = df["Documents"].sum()
        st.metric("Total Documents", total_docs)
    
    # Display table
    st.dataframe(
        df,
        column_config={
            "Module": st.column_config.TextColumn("Module Name", width="large"),
            "Key": st.column_config.TextColumn("Module Key", width="medium"),
            "Status": st.column_config.TextColumn("Status", width="small"),
            "Documents": st.column_config.NumberColumn("Documents", width="small")
        },
        hide_index=True,
        use_container_width=True
    )
    
    # Instructions
    st.markdown("---")
    st.subheader("📝 Getting Started")
    st.markdown("""
    **To index module documentation:**
    
    1. **Index a specific module:**
       ```bash
       python setup_module_documentation_index.py --module CI
       ```
    
    2. **Index all modules:**
       ```bash
       python setup_module_documentation_index.py --all
       ```
    
    3. **List module status:**
       ```bash
       python setup_module_documentation_index.py --list
       ```
    """)

elif page == "Module Details":
    st.header("🔍 Module Details")
    
    if not indexed_modules:
        st.warning("No modules have been indexed yet. Please run the indexing script first.")
        st.stop()
    
    # Module selection
    module_options = {mod["display_name"]: mod["name"] for mod in indexed_modules}
    selected_module_display = st.selectbox("Select Module", list(module_options.keys()))
    selected_module_key = module_options[selected_module_display]
    selected_module_enum = HarnessModule[selected_module_key]
    
    # Get module stats
    stats = manager.get_module_stats(selected_module_enum)
    
    # Display module info
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Module Name", selected_module_display)
        st.metric("Documents", stats.get("documents", 0))
    with col2:
        st.metric("Module Key", selected_module_key)
        st.metric("Collection Name", manager._get_collection_name(selected_module_enum))
    
    # Search in module
    st.markdown("---")
    st.subheader("🔎 Search in Module")
    
    search_query = st.text_input("Enter search query", placeholder="e.g., pipeline, deployment, API")
    search_k = st.slider("Number of results", 1, 10, 5)
    
    if st.button("Search") and search_query:
        with st.spinner(f"Searching in {selected_module_display}..."):
            try:
                context = manager.retrieve_module_context(selected_module_enum, search_query, k=search_k)
                
                if context:
                    st.success(f"Found {search_k} results")
                    st.markdown("### Search Results")
                    
                    # Split context by separator and display each result
                    results = context.split("---")
                    for i, result in enumerate(results, 1):
                        if result.strip():
                            with st.expander(f"Result {i}"):
                                st.markdown(result.strip())
                else:
                    st.warning("No results found for the search query.")
            except Exception as e:
                st.error(f"Error searching: {e}")

elif page == "Search Across Modules":
    st.header("🌐 Search Across Modules")
    
    if not indexed_modules:
        st.warning("No modules have been indexed yet. Please run the indexing script first.")
        st.stop()
    
    # Module selection for cross-search
    st.subheader("Select Modules to Search")
    
    # Allow selection of multiple modules
    module_options = {mod["display_name"]: mod["name"] for mod in indexed_modules}
    selected_modules_display = st.multiselect(
        "Choose modules to search in",
        list(module_options.keys()),
        default=list(module_options.keys())[:3]  # Default to first 3 modules
    )
    
    if not selected_modules_display:
        st.warning("Please select at least one module to search in.")
        st.stop()
    
    selected_modules = [HarnessModule[module_options[display]] for display in selected_modules_display]
    
    # Search parameters
    search_query = st.text_input("Enter search query", placeholder="e.g., API, configuration, deployment")
    search_k = st.slider("Results per module", 1, 5, 3)
    
    if st.button("Search Across Modules") and search_query:
        with st.spinner("Searching across selected modules..."):
            try:
                results = manager.search_across_modules(search_query, selected_modules, k=search_k)
                
                if results:
                    st.success(f"Search completed across {len(selected_modules)} modules")
                    
                    # Display results by module
                    for module_name, context in results.items():
                        st.markdown(f"### 📋 {module_name}")
                        
                        if context:
                            # Split context by separator and display each result
                            module_results = context.split("---")
                            for i, result in enumerate(module_results, 1):
                                if result.strip():
                                    with st.expander(f"{module_name} - Result {i}"):
                                        st.markdown(result.strip())
                        else:
                            st.info(f"No results found in {module_name}")
                        
                        st.markdown("---")
                else:
                    st.warning("No results found across the selected modules.")
            except Exception as e:
                st.error(f"Error searching across modules: {e}")

# Footer
st.markdown("---")
st.markdown("**💡 Tip:** Use specific keywords related to Harness functionality for better search results.")
