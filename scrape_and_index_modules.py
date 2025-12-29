#!/usr/bin/env python3
"""
Complete workflow to scrape SCS module URLs and index them into ChromaDB.
This script combines URL discovery and ChromaDB indexing in one step.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import json
from services.chroma_module_manager import HarnessModule, get_module_manager

# Updated module paths based on your corrections
MODULE_PATHS = {
    "CD_GITOPS": ("continuous-delivery", "Continuous Delivery & GitOps"),
    "CI": ("continuous-integration", "Continuous Integration"),
    "IDP": ("internal-developer-portal", "Internal Developer Portal"),
    "IACM": ("infrastructure-as-code-management", "Infrastructure as Code Management"),
    "DATABASE_DEVOPS": ("database-devops", "Database DevOps"),
    "ARTIFACT_REGISTRY": ("artifact-registry", "Artifact Registry"),
    "CLOUD_DEV_ENVIRONMENTS": ("cloud-development-environments", "Cloud Development Environments"),
    "FEATURE_MANAGEMENT": ("feature-management-experimentation", "Feature Management & Experimentation"),
    "CHAOS_ENGINEERING": ("chaos-engineering", "Chaos Engineering"),
    "AI_TEST_AUTOMATION": ("ai-test-automation", "AI Test Automation"),
    "AI_SRE": ("ai-sre", "AI SRE"),
    "APP_API_SECURITY_POSTURE": ("appsec-security-posture", "Application & API Security Posture"),
    "APP_API_RUNTIME_PROTECTION": ("appsec-runtime-protection", "Application & API Runtime Protection"),
    "APP_API_SECURITY_TESTING": ("appsec-security-testing", "Application & API Security Testing"),
    "SECURITY_TESTING_ORCHESTRATION": ("security-testing-orchestration", "Security Testing Orchestration"),
    "SUPPLY_CHAIN_SECURITY": ("software-supply-chain-assurance", "Supply Chain Security")
}

def discover_module_urls(module_path, module_name, max_pages=30):
    """
    Discover URLs for a specific module using the SSCA crawler pattern.
    """
    base_url = f"https://developer.harness.io/docs/{module_path}"
    discovered_urls = set()
    to_visit = {base_url}
    visited = set()
    
    print(f"🔍 Discovering URLs for: {module_name}")
    print(f"   Base URL: {base_url}")
    
    pages_crawled = 0
    
    while to_visit and pages_crawled < max_pages:
        current_url = to_visit.pop()
        
        if current_url in visited:
            continue
        
        # Only process URLs that belong to this module
        if f"/{module_path}" not in current_url:
            continue
        
        visited.add(current_url)
        pages_crawled += 1
        print(f"  [{pages_crawled:2d}] {current_url}")
        
        try:
            response = requests.get(current_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all links
            for link in soup.find_all('a', href=True):
                href = link['href']
                
                # Convert relative URLs to absolute
                absolute_url = urljoin(current_url, href)
                
                # Only include this module's documentation URLs
                if f"/docs/{module_path}" in absolute_url:
                    # Remove fragments and query parameters
                    parsed = urlparse(absolute_url)
                    clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                    
                    # Avoid duplicates
                    if (clean_url not in discovered_urls and 
                        clean_url not in visited and
                        clean_url != base_url):
                        discovered_urls.add(clean_url)
                        to_visit.add(clean_url)
            
            # Be respectful to the server
            time.sleep(0.3)
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            continue
    
    result = sorted(discovered_urls)
    print(f"  ✅ Found {len(result)} URLs")
    return result

def scrape_and_index_module(module_enum, module_key):
    """
    Scrape URLs for a module and index them into ChromaDB.
    """
    if module_key not in MODULE_PATHS:
        print(f"⚠️  No path configured for {module_key}")
        return False
    
    module_path, display_name = MODULE_PATHS[module_key]
    
    print(f"\n{'='*60}")
    print(f"Processing: {display_name}")
    print(f"{'='*60}")
    
    # Step 1: Discover URLs
    urls = discover_module_urls(module_path, display_name)
    
    if not urls:
        print(f"❌ No URLs found for {display_name}")
        return False
    
    # Step 2: Index into ChromaDB in batches to avoid timeouts
    print(f"\n📚 Indexing {len(urls)} URLs into ChromaDB...")
    
    try:
        manager = get_module_manager()
        
        # Process URLs in smaller batches to avoid connection issues
        batch_size = 20
        total_documents = 0
        
        for i in range(0, len(urls), batch_size):
            batch_urls = urls[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (len(urls) + batch_size - 1) // batch_size
            
            print(f"   Processing batch {batch_num}/{total_batches} ({len(batch_urls)} URLs)...")
            
            doc_sources = [{
                "name": f"Harness {display_name} Documentation (Batch {batch_num})",
                "urls": batch_urls
            }]
            
            try:
                manager.index_module_documentation(module_enum, doc_sources)
                print(f"   ✅ Batch {batch_num} completed")
            except Exception as batch_error:
                print(f"   ⚠️  Batch {batch_num} failed: {batch_error}")
                # Continue with next batch
                continue
        
        # Get final stats
        stats = manager.get_module_stats(module_enum)
        print(f"✅ Successfully indexed: {stats['documents']} documents total")
        
        return stats['documents'] > 0
        
    except Exception as e:
        print(f"❌ Error indexing {display_name}: {e}")
        return False

def main():
    """Main function to scrape and index all modules."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrape and index SCS module documentation")
    parser.add_argument("--module", help="Specific module to process (e.g., CI, FEATURE_MANAGEMENT)")
    parser.add_argument("--all", action="store_true", help="Process all modules")
    parser.add_argument("--list", action="store_true", help="List available modules")
    
    args = parser.parse_args()
    
    if args.list:
        print("📋 Available SCS Modules:")
        for i, (key, (path, name)) in enumerate(MODULE_PATHS.items(), 1):
            print(f"  {i:2d}. {key:<35} -> {name}")
        return
    
    print("🚀 SCS Module Documentation Scraper & Indexer")
    print("=" * 70)
    
    success_count = 0
    total_count = 0
    
    if args.module:
        # Process specific module
        module_key = args.module.upper()
        if module_key in MODULE_PATHS:
            try:
                module_enum = HarnessModule[module_key]
                total_count = 1
                if scrape_and_index_module(module_enum, module_key):
                    success_count = 1
            except KeyError:
                print(f"❌ Invalid module: {module_key}")
        else:
            print(f"❌ Module not found: {module_key}")
            print("Use --list to see available modules")
    
    elif args.all:
        # Process all modules
        for module_key in MODULE_PATHS.keys():
            try:
                module_enum = HarnessModule[module_key]
                total_count += 1
                if scrape_and_index_module(module_enum, module_key):
                    success_count += 1
            except KeyError:
                print(f"❌ Invalid module enum: {module_key}")
            except Exception as e:
                print(f"❌ Error processing {module_key}: {e}")
    
    else:
        # Show usage
        print("Usage:")
        print("  python3 scrape_and_index_modules.py --list                    # List modules")
        print("  python3 scrape_and_index_modules.py --module CI               # Process CI only")
        print("  python3 scrape_and_index_modules.py --module FEATURE_MANAGEMENT  # Process Feature Management")
        print("  python3 scrape_and_index_modules.py --all                     # Process all modules")
        return
    
    # Summary
    if total_count > 0:
        print(f"\n{'='*70}")
        print(f"📊 Processing Summary")
        print(f"{'='*70}")
        print(f"✅ Successfully processed: {success_count}/{total_count} modules")
        
        if success_count > 0:
            print(f"\n💡 Next steps:")
            print("1. Test the system: python3 demo_module_system.py")
            print("2. View module data: streamlit run tools/module_chromadb_manager.py")
            print("3. Use in API: GET /prd/parse_prd/?page_id=123&module=CI")

if __name__ == "__main__":
    main()
