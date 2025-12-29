"""
Update module URLs using the crawler pattern from discover_ssca_urls.py
This script extends the SSCA crawler to work with all SCS modules.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import re
from services.chroma_module_manager import HarnessModule

def discover_module_urls(module_path, module_name, max_pages=50):
    """
    Discover all URLs under a specific module's documentation section.
    Based on the pattern from discover_ssca_urls.py
    
    Args:
        module_path: The documentation path (e.g., "software-supply-chain-assurance")
        module_name: Human readable name for logging
        max_pages: Maximum number of pages to crawl
        
    Returns:
        List of discovered URLs
    """
    base_url = f"https://developer.harness.io/docs/{module_path}"
    discovered_urls = set()
    to_visit = {base_url}
    visited = set()
    
    print(f"🔍 Discovering URLs for: {module_name}")
    print(f"   Base URL: {base_url}")
    print("-" * 60)
    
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
        print(f"  [{pages_crawled:2d}] Crawling: {current_url}")
        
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
                    
                    # Avoid duplicates and ensure it's a documentation page
                    if (clean_url not in discovered_urls and 
                        clean_url not in visited and
                        clean_url != base_url):
                        discovered_urls.add(clean_url)
                        to_visit.add(clean_url)
            
            # Be respectful to the server
            time.sleep(0.5)
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            continue
    
    result = sorted(discovered_urls)
    print(f"  ✅ Found {len(result)} URLs for {module_name}")
    return result

# Mapping of SCS modules to their documentation paths
MODULE_PATHS = {
    HarnessModule.CD_GITOPS: [
        ("continuous-delivery", "Continuous Delivery & GitOps"),
    ],
    HarnessModule.CI: [
        ("continuous-integration", "Continuous Integration"),
    ],
    HarnessModule.IDP: [
        ("internal-developer-portal", "Internal Developer Portal"),
    ],
    HarnessModule.IACM: [
        ("infrastructure-as-code-management", "Infrastructure as Code Management"),
    ],
    HarnessModule.DATABASE_DEVOPS: [
        ("database-devops", "Database DevOps"),
    ],
    HarnessModule.ARTIFACT_REGISTRY: [
        ("artifact-registry", "Artifact Registry"),
    ],
    HarnessModule.CLOUD_DEV_ENVIRONMENTS: [
        ("cloud-development-environments", "Cloud Development Environments"),
    ],
    HarnessModule.FEATURE_MANAGEMENT: [
        ("feature-management-experimentation", "Feature Management & Experimentation"),
    ],
    HarnessModule.CHAOS_ENGINEERING: [
        ("chaos-engineering", "Chaos Engineering"),
    ],
    HarnessModule.AI_TEST_AUTOMATION: [
        ("ai-test-automation", "AI Test Automation"),
    ],
    HarnessModule.AI_SRE: [
        ("ai-sre", "AI SRE"),
    ],
    HarnessModule.APP_API_SECURITY_POSTURE: [
        ("appsec-security-posture", "Application & API Security Posture"),
    ],
    HarnessModule.APP_API_RUNTIME_PROTECTION: [
        ("appsec-runtime-protection", "Application & API Runtime Protection"),
    ],
    HarnessModule.APP_API_SECURITY_TESTING: [
        ("appsec-security-testing", "Application & API Security Testing"),
    ],
    HarnessModule.SECURITY_TESTING_ORCHESTRATION: [
        ("security-testing-orchestration", "Security Testing Orchestration"),
    ],
    HarnessModule.SUPPLY_CHAIN_SECURITY: [
        ("software-supply-chain-assurance", "Supply Chain Security"),
    ]
}

def discover_all_module_urls():
    """Discover URLs for all SCS modules."""
    
    print("🚀 SCS Module URL Discovery (Using SSCA Crawler Pattern)")
    print("=" * 80)
    
    all_results = {}
    
    for module, path_info_list in MODULE_PATHS.items():
        module_urls = []
        
        for path_info in path_info_list:
            module_path, display_name = path_info
            
            try:
                urls = discover_module_urls(module_path, display_name)
                module_urls.extend(urls)
            except Exception as e:
                print(f"❌ Error discovering URLs for {display_name}: {e}")
        
        # Remove duplicates and sort
        module_urls = sorted(list(set(module_urls)))
        
        all_results[module.name] = {
            "display_name": module.value,
            "urls": module_urls
        }
    
    return all_results

def generate_updated_config(results):
    """Generate updated MODULE_DOCUMENTATION_SOURCES configuration."""
    
    print("\n" + "=" * 80)
    print("📋 Updated MODULE_DOCUMENTATION_SOURCES Configuration")
    print("=" * 80)
    print("\n# Replace MODULE_DOCUMENTATION_SOURCES in setup_module_documentation_index.py:")
    print()
    print("MODULE_DOCUMENTATION_SOURCES = {")
    
    # Group modules by category
    core_modules = ['CD_GITOPS', 'CI', 'IDP', 'IACM', 'DATABASE_DEVOPS', 'ARTIFACT_REGISTRY', 'CLOUD_DEV_ENVIRONMENTS']
    feature_modules = ['FEATURE_MANAGEMENT', 'CHAOS_ENGINEERING', 'AI_TEST_AUTOMATION', 'AI_SRE']
    security_modules = ['APP_API_SECURITY_POSTURE', 'APP_API_RUNTIME_PROTECTION', 'APP_API_SECURITY_TESTING', 'SECURITY_TESTING_ORCHESTRATION', 'SUPPLY_CHAIN_SECURITY']
    
    def print_module_group(title, module_list):
        print(f"    # {title}")
        for module_key in module_list:
            if module_key in results and results[module_key]["urls"]:
                data = results[module_key]
                print(f"    HarnessModule.{module_key}: [")
                print(f"        {{")
                print(f"            \"name\": \"Harness {data['display_name']} Documentation\",")
                print(f"            \"urls\": [")
                
                # Limit URLs to prevent overwhelming output
                urls_to_show = data["urls"][:15]  # Show first 15 URLs
                for url in urls_to_show:
                    print(f"                \"{url}\",")
                
                if len(data["urls"]) > 15:
                    print(f"                # ... and {len(data['urls']) - 15} more URLs")
                
                print(f"            ]")
                print(f"        }}")
                print(f"    ],")
            else:
                print(f"    # HarnessModule.{module_key}: No URLs discovered")
        print()
    
    print_module_group("Core Platform Modules", core_modules)
    print_module_group("Feature & Testing Modules", feature_modules)
    print_module_group("Security Modules", security_modules)
    
    print("}")

def save_results_to_file(results, filename="discovered_scs_urls_complete.json"):
    """Save complete results to JSON file."""
    import json
    
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📄 Complete results saved to: {filename}")

def main():
    """Main function."""
    print("Starting comprehensive SCS module URL discovery...")
    print("This will crawl all SCS module documentation sections.")
    print("⏱️  This may take 10-15 minutes to complete all modules.")
    print()
    
    # Discover URLs for all modules
    results = discover_all_module_urls()
    
    # Print summary
    print("\n" + "=" * 80)
    print("📊 Discovery Summary")
    print("=" * 80)
    
    total_urls = 0
    for module_key, data in results.items():
        url_count = len(data["urls"])
        total_urls += url_count
        status = "✅" if url_count > 0 else "❌"
        print(f"{status} {data['display_name']:<45} {url_count:>3} URLs")
    
    print(f"\n🎯 Total URLs discovered: {total_urls}")
    
    # Save complete results
    save_results_to_file(results)
    
    # Generate updated configuration
    generate_updated_config(results)
    
    # Save configuration to file
    config_lines = []
    config_lines.append("MODULE_DOCUMENTATION_SOURCES = {")
    
    for module_key, data in results.items():
        if data["urls"]:
            config_lines.append(f"    HarnessModule.{module_key}: [")
            config_lines.append(f"        {{")
            config_lines.append(f"            \"name\": \"Harness {data['display_name']} Documentation\",")
            config_lines.append(f"            \"urls\": [")
            for url in data["urls"]:
                config_lines.append(f"                \"{url}\",")
            config_lines.append(f"            ]")
            config_lines.append(f"        }}")
            config_lines.append(f"    ],")
    
    config_lines.append("}")
    
    with open("updated_module_documentation_sources.py", "w") as f:
        f.write("\n".join(config_lines))
    
    print(f"\n📄 Python configuration saved to: updated_module_documentation_sources.py")
    
    print(f"\n💡 Next steps:")
    print("1. Review the discovered URLs in the JSON file")
    print("2. Copy the configuration from updated_module_documentation_sources.py")
    print("3. Replace MODULE_DOCUMENTATION_SOURCES in setup_module_documentation_index.py")
    print("4. Run: python setup_module_documentation_index.py --all")

if __name__ == "__main__":
    main()
