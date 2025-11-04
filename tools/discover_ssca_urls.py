"""
Discover all SSCA documentation URLs from Harness docs.
This script crawls the SSCA section to find all available pages.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

def discover_ssca_urls(base_url="https://developer.harness.io/docs/software-supply-chain-assurance"):
    """
    Discover all URLs under the SSCA documentation section.
    
    Args:
        base_url: The base URL of the SSCA documentation
        
    Returns:
        List of discovered URLs
    """
    discovered_urls = set()
    to_visit = {base_url}
    visited = set()
    
    print(f"Starting discovery from: {base_url}")
    print("=" * 80)
    
    while to_visit:
        current_url = to_visit.pop()
        
        if current_url in visited:
            continue
        
        # Only process SSCA URLs
        if "/software-supply-chain-assurance" not in current_url:
            continue
        
        visited.add(current_url)
        print(f"Crawling: {current_url}")
        
        try:
            response = requests.get(current_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all links
            for link in soup.find_all('a', href=True):
                href = link['href']
                
                # Convert relative URLs to absolute
                absolute_url = urljoin(current_url, href)
                
                # Only include SSCA documentation URLs
                if "/docs/software-supply-chain-assurance" in absolute_url:
                    # Remove fragments and query parameters
                    parsed = urlparse(absolute_url)
                    clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                    
                    # Avoid duplicates and non-doc URLs
                    if clean_url not in discovered_urls and clean_url not in visited:
                        discovered_urls.add(clean_url)
                        to_visit.add(clean_url)
            
            # Be respectful to the server
            time.sleep(0.5)
            
        except Exception as e:
            print(f"  Error: {e}")
            continue
    
    return sorted(discovered_urls)


def main():
    """Discover and print all SSCA URLs."""
    print("SSCA Documentation URL Discovery")
    print("=" * 80)
    print()
    
    urls = discover_ssca_urls()
    
    print()
    print("=" * 80)
    print(f"✅ Discovery complete! Found {len(urls)} URLs")
    print("=" * 80)
    print()
    
    # Print in Python list format for easy copy-paste
    print("# Copy these URLs to setup_documentation_index.py:")
    print()
    for url in urls:
        print(f'                "{url}",')
    
    # Also save to file
    with open("discovered_ssca_urls.txt", "w") as f:
        for url in urls:
            f.write(f"{url}\n")
    
    print()
    print(f"📄 URLs also saved to: discovered_ssca_urls.txt")


if __name__ == "__main__":
    main()
