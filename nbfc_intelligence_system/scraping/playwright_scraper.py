"""
Web scraping using Playwright
Handles both static and JavaScript-heavy websites
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import logging
import time
from typing import Dict, Optional, List
from config.settings import settings

logger = logging.getLogger(__name__)

class PlaywrightScraper:
    """Playwright-based web scraper"""
    
    def __init__(self):
        self.timeout = settings.SCRAPE_TIMEOUT
        self.user_agent = settings.USER_AGENT
    
    def scrape_nbfc(self, url: str) -> Optional[Dict[str, str]]:
        """
        Scrape NBFC website
        
        Args:
            url: Website URL
            
        Returns:
            Dict with scraped HTML content by page type
        """
        logger.info(f"→ Scraping: {url}")
        
        collected_content = {}
        scraped_pages = []
        
        try:
            with sync_playwright() as p:
                # Launch browser
                browser = p.chromium.launch(
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                # Create context with custom user agent
                context = browser.new_context(
                    user_agent=self.user_agent,
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = context.new_page()
                
                # Visit homepage
                if self._visit_page(page, url, "homepage", collected_content, scraped_pages):
                    # Try to find and visit About page
                    self._visit_about_page(page, collected_content, scraped_pages)
                    
                    # Try to find and visit Products page
                    self._visit_products_page(page, collected_content, scraped_pages)
                    
                    # Try to find and visit Investors page (optional)
                    self._visit_investors_page(page, collected_content, scraped_pages)
                
                browser.close()
            
            if collected_content:
                logger.info(f"  ✓ Scraped {len(collected_content)} pages")
                return {
                    'content': collected_content,
                    'scraped_pages': scraped_pages,
                    'success': True
                }
            else:
                logger.warning(f"  ⚠ No content scraped from {url}")
                return None
                
        except Exception as e:
            logger.error(f"  ✗ Scraping error: {str(e)}")
            return None
    
    def _visit_page(self, page, url: str, page_type: str, content_dict: Dict, pages_list: List) -> bool:
        """Visit a single page and extract content"""
        try:
            logger.info(f"  • Loading {page_type}...")
            page.goto(url, timeout=self.timeout, wait_until='domcontentloaded')
            
            # Wait for dynamic content
            page.wait_for_timeout(2000)
            
            # Get HTML content
            html_content = page.content()
            content_dict[page_type] = html_content
            pages_list.append(url)
            
            logger.info(f"    ✓ {page_type}: {len(html_content)} chars")
            return True
            
        except PlaywrightTimeoutError:
            logger.warning(f"    ✗ {page_type} timeout")
            return False
        except Exception as e:
            logger.warning(f"    ✗ {page_type} error: {str(e)}")
            return False
    
    def _visit_about_page(self, page, content_dict: Dict, pages_list: List) -> bool:
        """Try to find and visit About page"""
        logger.info("  • Looking for About page...")
        
        about_selectors = [
            'a:has-text("About Us")',
            'a:has-text("About")',
            'a:has-text("Company")',
            'a:has-text("Who We Are")',
            'a[href*="about"]',
            'a[href*="company"]'
        ]
        
        for selector in about_selectors:
            try:
                element = page.locator(selector).first
                if element.count() > 0:
                    href = element.get_attribute('href')
                    if href:
                        # Handle relative URLs
                        if href.startswith('/'):
                            href = page.url.rstrip('/') + href
                        elif not href.startswith('http'):
                            continue
                        
                        element.click()
                        page.wait_for_load_state('domcontentloaded')
                        page.wait_for_timeout(2000)
                        
                        html_content = page.content()
                        content_dict['about'] = html_content
                        pages_list.append(page.url)
                        
                        logger.info(f"    ✓ About page: {len(html_content)} chars")
                        
                        # Go back to homepage
                        page.go_back()
                        page.wait_for_load_state('domcontentloaded')
                        return True
            except:
                continue
        
        logger.info("    ⚠ About page not found")
        return False
    
    def _visit_products_page(self, page, content_dict: Dict, pages_list: List) -> bool:
        """Try to find and visit Products/Services page"""
        logger.info("  • Looking for Products page...")
        
        product_selectors = [
            'a:has-text("Products")',
            'a:has-text("Services")',
            'a:has-text("Our Products")',
            'a:has-text("What We Offer")',
            'a[href*="product"]',
            'a[href*="service"]',
            'a[href*="loan"]'
        ]
        
        for selector in product_selectors:
            try:
                element = page.locator(selector).first
                if element.count() > 0:
                    href = element.get_attribute('href')
                    if href:
                        # Handle relative URLs
                        if href.startswith('/'):
                            href = page.url.rstrip('/') + href
                        elif not href.startswith('http'):
                            continue
                        
                        element.click()
                        page.wait_for_load_state('domcontentloaded')
                        page.wait_for_timeout(2000)
                        
                        html_content = page.content()
                        content_dict['products'] = html_content
                        pages_list.append(page.url)
                        
                        logger.info(f"    ✓ Products page: {len(html_content)} chars")
                        
                        # Go back to homepage
                        page.go_back()
                        page.wait_for_load_state('domcontentloaded')
                        return True
            except:
                continue
        
        logger.info("    ⚠ Products page not found")
        return False
    
    def _visit_investors_page(self, page, content_dict: Dict, pages_list: List) -> bool:
        """Try to find and visit Investors page (optional)"""
        logger.info("  • Looking for Investors page...")
        
        investor_selectors = [
            'a:has-text("Investors")',
            'a:has-text("Investor Relations")',
            'a:has-text("Partners")',
            'a[href*="investor"]',
            'a[href*="partner"]'
        ]
        
        for selector in investor_selectors:
            try:
                element = page.locator(selector).first
                if element.count() > 0:
                    href = element.get_attribute('href')
                    if href:
                        # Handle relative URLs
                        if href.startswith('/'):
                            href = page.url.rstrip('/') + href
                        elif not href.startswith('http'):
                            continue
                        
                        element.click()
                        page.wait_for_load_state('domcontentloaded')
                        page.wait_for_timeout(2000)
                        
                        html_content = page.content()
                        content_dict['investors'] = html_content
                        pages_list.append(page.url)
                        
                        logger.info(f"    ✓ Investors page: {len(html_content)} chars")
                        return True
            except:
                continue
        
        logger.info("    ⚠ Investors page not found")
        return False


# Create global scraper instance - THIS LINE IS CRITICAL
scraper = PlaywrightScraper()