"""
HTML content cleaning and text extraction
"""

from bs4 import BeautifulSoup
import re
import logging
from typing import Dict
from config.settings import settings

logger = logging.getLogger(__name__)

class ContentCleaner:
    """Clean and extract text from HTML"""
    
    @staticmethod
    def clean_html_to_text(html_content: str) -> str:
        """
        Convert HTML to clean text
        
        Args:
            html_content: Raw HTML string
            
        Returns:
            Cleaned text string
        """
        if not html_content:
            return ""
        
        try:
            soup = BeautifulSoup(html_content, 'lxml')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 
                               'header', 'aside', 'iframe', 'noscript',
                               'button', 'form']):
                element.decompose()
            
            # Remove common noise elements by class/id
            noise_patterns = ['cookie', 'popup', 'banner', 'advertisement', 
                            'social-media', 'share', 'menu', 'sidebar']
            
            for pattern in noise_patterns:
                for element in soup.find_all(class_=re.compile(pattern, re.I)):
                    element.decompose()
                for element in soup.find_all(id=re.compile(pattern, re.I)):
                    element.decompose()
            
            # Get text
            text = soup.get_text(separator=' ', strip=True)
            
            # Clean whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Remove excessive whitespace
            text = re.sub(r'\s+', ' ', text)
            
            return text
            
        except Exception as e:
            logger.error(f"Error cleaning HTML: {e}")
            return ""
    
    @staticmethod
    def clean_multiple_pages(content_dict: Dict[str, str]) -> str:
        """
        Clean multiple pages and combine
        
        Args:
            content_dict: Dict of page_type -> HTML content
            
        Returns:
            Combined cleaned text
        """
        cleaned_texts = []
        
        for page_type, html_content in content_dict.items():
            cleaned = ContentCleaner.clean_html_to_text(html_content)
            if cleaned:
                cleaned_texts.append(cleaned)
        
        # Combine all text
        full_text = ' '.join(cleaned_texts)
        
        # Limit to max length for LLM
        if len(full_text) > settings.MAX_CONTENT_LENGTH:
            full_text = full_text[:settings.MAX_CONTENT_LENGTH]
        
        logger.info(f"  ✓ Cleaned content: {len(full_text)} chars")
        
        return full_text


# Create global cleaner instance - ADD THIS LINE
cleaner = ContentCleaner()