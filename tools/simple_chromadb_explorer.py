#!/usr/bin/env python3
"""
Simple ChromaDB Explorer - Direct directory analysis
Shows all Harness modules without requiring complex dependencies
"""

import os
import sqlite3
from pathlib import Path

def get_module_display_name(collection_name):
    """Convert collection name to display name."""
    name_mapping = {
        'harness_ci': 'Continuous Integration (CI)',
        'harness_cd_gitops': 'Continuous Deployment & GitOps',
        'harness_chaos_engineering': 'Chaos Engineering',
        'harness_feature_management': 'Feature Management',
        'harness_security_testing_orchestration': 'Security Testing Orchestration (STO)',
        'harness_supply_chain_security': 'Supply Chain Security (SCS)',
        'harness_idp': 'Internal Developer Portal (IDP)',
        'harness_iacm': 'Infrastructure as Code Management (IaCM)',
        'harness_ai_sre': 'AI Site Reliability Engineering',
        'harness_ai_test_automation': 'AI Test Automation',
        'harness_app_api_runtime_protection': 'App & API Runtime Protection',
        'harness_app_api_security_posture': 'App & API Security Posture',
        'harness_app_api_security_testing': 'App & API Security Testing',
        'harness_artifact_registry': 'Artifact Registry',
        'harness_cloud_dev_environments': 'Cloud Development Environments',
        'harness_database_devops': 'Database DevOps',
        'langchain': 'Legacy SCS Collection'
    }
    return name_mapping.get(collection_name, collection_name.replace('harness_', '').replace('_', ' ').title())

def analyze_chromadb_directory():
    """Analyze ChromaDB directory structure."""
    
    print("=" * 100)
    print("🗄️  HARNESS MODULES CHROMADB DIRECTORY ANALYSIS")
    print("=" * 100)
    print()
    
    chroma_path = Path("./chroma_db")
    
    if not chroma_path.exists():
        print("❌ ChromaDB directory not found!")
        return
    
    print(f"✅ ChromaDB found at: {chroma_path.absolute()}")
    print()
    
    # Get all subdirectories (collections)
    collections = []
    for item in chroma_path.iterdir():
        if item.is_dir() and not item.name.startswith('.'):
            collections.append(item.name)
    
    # Check SQLite database for more info
    sqlite_path = chroma_path / "chroma.sqlite3"
    collection_counts = {}
    
    if sqlite_path.exists():
        try:
            conn = sqlite3.connect(str(sqlite_path))
            cursor = conn.cursor()
            
            # Try to get collection info from SQLite
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            
            print(f"📊 SQLite Database Info:")
            print(f"   Database size: {sqlite_path.stat().st_size / 1024 / 1024:.1f} MB")
            print(f"   Tables found: {len(tables)}")
            print()
            
            # Try to get collection counts if possible
            for table in tables:
                table_name = table[0]
                if 'collection' in table_name.lower():
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                        count = cursor.fetchone()[0]
                        collection_counts[table_name] = count
                    except:
                        pass
            
            conn.close()
            
        except Exception as e:
            print(f"⚠️  Could not read SQLite database: {e}")
    
    # Display collections
    print("📋 DISCOVERED HARNESS MODULES:")
    print("=" * 100)
    
    collections.sort()
    total_collections = len(collections)
    
    for i, collection_name in enumerate(collections, 1):
        display_name = get_module_display_name(collection_name)
        collection_path = chroma_path / collection_name
        
        # Count files in collection directory
        file_count = 0
        total_size = 0
        
        try:
            for file_path in collection_path.rglob('*'):
                if file_path.is_file():
                    file_count += 1
                    total_size += file_path.stat().st_size
        except:
            pass
        
        size_mb = total_size / 1024 / 1024
        
        print(f"\n{i:2}. {display_name}")
        print(f"    Directory: {collection_name}")
        print(f"    Files: {file_count}")
        print(f"    Size: {size_mb:.1f} MB")
        
        # Show directory contents
        try:
            contents = list(collection_path.iterdir())
            if contents:
                print(f"    Contents: {', '.join([c.name for c in contents[:3]])}{'...' if len(contents) > 3 else ''}")
        except:
            pass
        
        print("-" * 100)
    
    # Summary
    print(f"\n✅ SUMMARY:")
    print("=" * 100)
    print(f"   Total Harness Modules: {total_collections}")
    print(f"   ChromaDB Location: {chroma_path.absolute()}")
    
    # Show module categories
    categories = {
        'Core DevOps': ['harness_ci', 'harness_cd_gitops', 'harness_chaos_engineering'],
        'Security': ['harness_security_testing_orchestration', 'harness_supply_chain_security', 
                    'harness_app_api_runtime_protection', 'harness_app_api_security_posture', 
                    'harness_app_api_security_testing'],
        'AI & Automation': ['harness_ai_sre', 'harness_ai_test_automation'],
        'Platform': ['harness_idp', 'harness_iacm', 'harness_feature_management', 
                    'harness_artifact_registry', 'harness_cloud_dev_environments', 
                    'harness_database_devops'],
        'Legacy': ['langchain']
    }
    
    print(f"\n📂 MODULE CATEGORIES:")
    print("-" * 100)
    
    for category, modules in categories.items():
        found_modules = [m for m in modules if m in collections]
        if found_modules:
            print(f"   {category}: {len(found_modules)} modules")
            for module in found_modules:
                print(f"     - {get_module_display_name(module)}")
    
    print("\n💡 NEXT STEPS:")
    print("=" * 100)
    print("   1. Use the Streamlit module manager: streamlit run tools/module_chromadb_manager.py")
    print("   2. Install missing dependencies: pip install -r requirements.txt")
    print("   3. Use module-specific search tools in the tools/ directory")
    print("=" * 100)

if __name__ == "__main__":
    analyze_chromadb_directory()
