"""
Enhanced web search with multiple fallbacks
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import logging
import time
import re

logger = logging.getLogger(__name__)

class WebSearch:
    """Search for NBFC websites with multiple methods"""
    
    @staticmethod
    def clean_nbfc_name(name):
        """Clean NBFC name for better search results"""
        # Remove common suffixes that confuse search
        suffixes = [
            r'\(.*?\)',  # Remove anything in parentheses
            r'Private Limited',
            r'Pvt\.?\s*Ltd\.?',
            r'P\.?\s*Ltd\.?',
            r'Limited',
            r'Ltd\.?',
            r'Private',
            r'Pvt\.?'
        ]
        
        clean_name = name
        for suffix in suffixes:
            clean_name = re.sub(suffix, '', clean_name, flags=re.IGNORECASE)
        
        clean_name = clean_name.strip()
        return clean_name
    
    @staticmethod
    def search_nbfc_website(nbfc_name: str, retries: int = 2) -> str:
        """
        Search for NBFC official website using multiple methods
        """
        logger.info(f"  → Searching for: {nbfc_name}")
        
        # Method 1: Try direct domain guess
        website = WebSearch._try_direct_domain(nbfc_name)
        if website:
            return website
        
        # Method 2: Try Google search (simple)
        website = WebSearch._try_google_search(nbfc_name)
        if website:
            return website
        
        # Method 3: Try DuckDuckGo
        website = WebSearch._try_duckduckgo(nbfc_name, retries)
        if website:
            return website
        
        logger.error(f"  ✗ Could not find website for {nbfc_name}")
        return ""
    
    @staticmethod
    def _try_direct_domain(nbfc_name):
        """Try common domain patterns"""
        clean_name = WebSearch.clean_nbfc_name(nbfc_name)
        
        # Remove spaces and special chars
        domain_base = re.sub(r'[^a-zA-Z0-9]', '', clean_name).lower()
        
        # Try common patterns
        patterns = [
            f"https://www.{domain_base}.com",
            f"https://www.{domain_base}.co.in",
            f"https://{domain_base}.com",
            f"https://{domain_base}.co.in",
        ]
        
        for url in patterns:
            try:
                response = requests.head(url, timeout=5, allow_redirects=True)
                if response.status_code == 200:
                    logger.info(f"  ✓ Found via direct: {url}")
                    return url
            except:
                continue
        
        return None
    
    @staticmethod
    def _try_google_search(nbfc_name):
        """Try Google search (simple method)"""
        try:
            clean_name = WebSearch.clean_nbfc_name(nbfc_name)
            query = f"{clean_name} NBFC official website"
            
            # Use Google custom search (simpler, less likely to be blocked)
            search_url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(search_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find first search result link
                for link in soup.find_all('a'):
                    href = link.get('href', '')
                    if '/url?q=' in href:
                        url = href.split('/url?q=')[1].split('&')[0]
                        url = urllib.parse.unquote(url)
                        
                        if url.startswith('http') and 'google.com' not in url:
                            logger.info(f"  ✓ Found via Google: {url}")
                            return url
            
        except Exception as e:
            logger.debug(f"Google search failed: {e}")
        
        return None
    
    @staticmethod
    def _try_duckduckgo(nbfc_name, retries):
        """Original DuckDuckGo method"""
        clean_name = WebSearch.clean_nbfc_name(nbfc_name)
        
        for attempt in range(retries):
            try:
                query = f"{clean_name} NBFC official website India"
                encoded_query = urllib.parse.quote_plus(query)
                search_url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(search_url, headers=headers, timeout=10)
                
                if response.status_code != 200:
                    logger.warning(f"  ⚠ Search returned status {response.status_code}")
                    time.sleep(2 ** attempt)
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                result_links = soup.find_all('a', class_='result__a')
                
                if not result_links:
                    continue
                
                first_link = result_links[0]
                href = first_link.get('href')
                
                if not href:
                    continue
                
                if 'uddg=' in href:
                    url = urllib.parse.unquote(href.split('uddg=')[1].split('&')[0])
                else:
                    url = href
                
                if url.startswith('http') and '.' in url:
                    logger.info(f"  ✓ Found: {url}")
                    return url
                
            except Exception as e:
                logger.warning(f"  ⚠ Search error: {str(e)}")
                time.sleep(2 ** attempt)
                continue
        
        return ""


# Create global search instance
web_search = WebSearch()