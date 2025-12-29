"""
Demo script to showcase the module-based ChromaDB system.
This script demonstrates how to use the module-specific functionality.
"""

import logging
from services.chroma_module_manager import get_module_manager, HarnessModule

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def demo_module_system():
    """Demonstrate the module-based ChromaDB system."""
    
    print("🚀 Demo: Harness Module-Based ChromaDB System")
    print("=" * 60)
    
    # Initialize module manager
    manager = get_module_manager()
    
    # 1. List available modules
    print("\n📋 Available Harness Modules:")
    available_modules = manager.get_available_modules()
    for i, module in enumerate(available_modules, 1):
        print(f"  {i}. {module['display_name']} ({module['name']})")
    
    # 2. Check indexed modules
    print("\n✅ Currently Indexed Modules:")
    indexed_modules = manager.get_indexed_modules()
    if indexed_modules:
        for module in indexed_modules:
            module_enum = HarnessModule[module['name']]
            stats = manager.get_module_stats(module_enum)
            print(f"  • {module['display_name']}: {stats['documents']} documents")
    else:
        print("  No modules have been indexed yet.")
        print("  Run: python setup_module_documentation_index.py --list")
    
    # 3. Demonstrate module-specific search (if modules are indexed)
    if indexed_modules:
        print("\n🔍 Demo: Module-Specific Search")
        # Use the first indexed module for demo
        demo_module = HarnessModule[indexed_modules[0]['name']]
        print(f"Searching in {demo_module.value}...")
        
        # Sample search queries
        sample_queries = [
            "pipeline configuration",
            "API integration", 
            "deployment process",
            "security settings"
        ]
        
        for query in sample_queries:
            try:
                context = manager.retrieve_module_context(demo_module, query, k=2)
                if context:
                    print(f"  ✓ Found results for '{query}' ({len(context)} chars)")
                else:
                    print(f"  ✗ No results for '{query}'")
            except Exception as e:
                print(f"  ✗ Error searching for '{query}': {e}")
    
    # 4. Show how to use with PRD content
    print("\n📄 Demo: PRD Context Retrieval")
    sample_prd = """
    Feature: Automated Pipeline Deployment
    
    As a DevOps engineer, I want to automatically deploy applications 
    using CI/CD pipelines with proper security scanning and approval workflows.
    
    Requirements:
    - Automated build and test execution
    - Security vulnerability scanning
    - Manual approval gates for production
    - Rollback capabilities
    """
    
    if indexed_modules:
        demo_module = HarnessModule[indexed_modules[0]['name']]
        print(f"Getting {demo_module.value} context for sample PRD...")
        
        try:
            context = manager.get_module_context_for_prd(
                demo_module, 
                sample_prd, 
                confluence_id="DEMO-123"
            )
            
            if context:
                print(f"  ✓ Retrieved {len(context)} characters of context")
                # Show first 200 characters
                preview = context[:200] + "..." if len(context) > 200 else context
                print(f"  Preview: {preview}")
            else:
                print("  ✗ No context retrieved")
        except Exception as e:
            print(f"  ✗ Error retrieving context: {e}")
    
    # 5. Instructions for getting started
    print("\n🛠️  Getting Started:")
    print("1. Index module documentation:")
    print("   python setup_module_documentation_index.py --module CI")
    print("   python setup_module_documentation_index.py --all")
    
    print("\n2. View module management UI:")
    print("   streamlit run tools/module_chromadb_manager.py")
    
    print("\n3. Use the main UI with module selection:")
    print("   streamlit run streamlit_ui.py")
    
    print("\n4. API endpoints now support module parameter:")
    print("   GET /prd/parse_prd/?page_id=123&module=CI")
    print("   POST /file/parse_file/ (with module in form data)")
    
    print("\n" + "=" * 60)
    print("✨ Module-based ChromaDB system is ready!")

if __name__ == "__main__":
    demo_module_system()
