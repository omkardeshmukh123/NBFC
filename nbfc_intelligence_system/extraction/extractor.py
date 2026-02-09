"""
Main extraction logic using LLM
"""

import json
import re
import logging
import time
from typing import Dict, Optional
from extraction.ollama_client import ollama_client
from extraction.prompts import (
    get_company_overview_prompt,
    get_lending_focus_prompt,
    get_products_prompt,
    get_investors_prompt
)
from config.settings import settings

logger = logging.getLogger(__name__)

class NBFCExtractor:
    """Extract structured data from NBFC content using LLM"""
    
    def __init__(self):
        self.ollama = ollama_client
    
    def extract_all(self, content: str) -> Optional[Dict]:
        """
        Extract all data from content
        
        Args:
            content: Cleaned text content
            
        Returns:
            Dict with extracted data and metadata
        """
        logger.info("\n→ Extracting data with LLM...")
        
        start_time = time.time()
        extracted_data = {}
        
        # Extract company overview
        overview = self._extract_company_overview(content)
        if overview:
            extracted_data.update(overview)
        
        # Extract lending focus (MOST IMPORTANT)
        lending_focus = self._extract_lending_focus(content)
        if lending_focus:
            extracted_data['lending_focus'] = lending_focus
        
        # Extract products
        products = self._extract_products(content)
        if products:
            extracted_data['products'] = products
        
        # Extract investors
        investors = self._extract_investors(content)
        if investors:
            extracted_data['investors'] = investors
        
        # Calculate confidence score
        confidence = self._calculate_confidence(extracted_data)
        
        extraction_time = time.time() - start_time
        
        logger.info(f"  ✓ Extraction complete (confidence: {confidence:.0%}, time: {extraction_time:.1f}s)")
        
        return {
            'data': extracted_data,
            'confidence': confidence,
            'extraction_time': extraction_time
        }
    
    def _extract_company_overview(self, content: str) -> Optional[Dict]:
        """Extract company overview"""
        logger.info("  • Extracting company overview...")
        
        prompt = get_company_overview_prompt(content)
        response = self.ollama.generate(prompt)
        
        if not response:
            return None
        
        return self._parse_json_response(response)
    
    def _extract_lending_focus(self, content: str) -> Optional[list]:
        """Extract lending focus (CRITICAL)"""
        logger.info("  • Extracting lending focus...")
        
        prompt = get_lending_focus_prompt(content)
        response = self.ollama.generate(prompt)
        
        if not response:
            return []
        
        parsed = self._parse_json_response(response)
        if parsed and 'lending_focus' in parsed:
            return parsed['lending_focus']
        
        return []
    
    def _extract_products(self, content: str) -> Optional[list]:
        """Extract products"""
        logger.info("  • Extracting products...")
        
        prompt = get_products_prompt(content)
        response = self.ollama.generate(prompt)
        
        if not response:
            return []
        
        parsed = self._parse_json_response(response)
        if parsed and 'products' in parsed:
            return parsed['products']
        
        return []
    
    def _extract_investors(self, content: str) -> Optional[Dict]:
        """Extract investors"""
        logger.info("  • Extracting investors...")
        
        prompt = get_investors_prompt(content)
        response = self.ollama.generate(prompt)
        
        if not response:
            return {}
        
        parsed = self._parse_json_response(response)
        if parsed and 'investors' in parsed:
            return parsed['investors']
        
        return {}
    
    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """Parse JSON from LLM response"""
        try:
            # Try to find JSON in response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                return data
            else:
                logger.warning("  ⚠ No JSON found in response")
                return None
                
        except json.JSONDecodeError as e:
            logger.warning(f"  ⚠ JSON parse error: {e}")
            return None
    
    def _calculate_confidence(self, data: Dict) -> float:
        """
        Calculate confidence score based on data completeness
        
        Weights:
        - Description: 20%
        - Lending Focus: 40% (MOST IMPORTANT)
        - Products: 25%
        - Investors: 15%
        """
        score = 0.0
        
        # Description (20%)
        if data.get('description') and data['description'] != "Not mentioned" and len(data['description']) > 20:
            score += 0.20
        
        # Lending Focus (40% - MOST IMPORTANT)
        lending_focus = data.get('lending_focus', [])
        if isinstance(lending_focus, list) and len(lending_focus) > 0:
            # Check if any have high confidence
            high_conf = any(item.get('confidence') == 'High' for item in lending_focus)
            if high_conf:
                score += 0.40
            else:
                score += 0.20  # Partial credit for medium/low confidence
        
        # Products (25%)
        products = data.get('products', [])
        if isinstance(products, list) and len(products) > 0:
            score += 0.25
        
        # Investors (15%)
        investors = data.get('investors', {})
        if isinstance(investors, dict):
            # Check if any category has data
            has_investors = any(
                investors.get(key) for key in ['banks', 'pe_investors', 'parent_company', 'government']
            )
            if has_investors:
                score += 0.15
        
        return round(score, 2)


# Create global extractor instance
# Create global extractor instance
extractor = NBFCExtractor()