"""
Confidence scoring logic
"""

import logging
from typing import Dict

logger = logging.getLogger(__name__)

class ConfidenceScorer:
    """Calculate confidence scores for extracted data"""
    
    @staticmethod
    def calculate_score(extracted_data: Dict) -> float:
        """
        Calculate overall confidence score
        
        Args:
            extracted_data: Dict with extracted NBFC data
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        score = 0.0
        
        # Description (20%)
        if extracted_data.get('description'):
            desc = extracted_data['description']
            if desc and desc != "Not mentioned" and len(desc) > 20:
                score += 0.20
        
        # Lending Focus (40% - MOST IMPORTANT)
        lending_focus = extracted_data.get('lending_focus', [])
        if isinstance(lending_focus, list) and len(lending_focus) > 0:
            # Weight by confidence levels
            high_conf_count = sum(1 for item in lending_focus if item.get('confidence') == 'High')
            medium_conf_count = sum(1 for item in lending_focus if item.get('confidence') == 'Medium')
            
            if high_conf_count > 0:
                score += 0.40
            elif medium_conf_count > 0:
                score += 0.25
            else:
                score += 0.10
        
        # Products (25%)
        products = extracted_data.get('products', [])
        if isinstance(products, list):
            if len(products) >= 3:
                score += 0.25
            elif len(products) > 0:
                score += 0.15
        
        # Investors (15%)
        investors = extracted_data.get('investors', {})
        if isinstance(investors, dict):
            investor_count = sum([
                len(investors.get('banks', [])),
                len(investors.get('pe_investors', [])),
                len(investors.get('government', [])),
                1 if investors.get('parent_company') else 0
            ])
            
            if investor_count >= 2:
                score += 0.15
            elif investor_count > 0:
                score += 0.08
        
        return round(min(score, 1.0), 2)
    
    @staticmethod
    def calculate_completeness(extracted_data: Dict) -> float:
        """Calculate data completeness score"""
        fields = [
            'description',
            'established_year',
            'headquarters',
            'lending_focus',
            'products',
            'investors'
        ]
        
        filled_count = 0
        
        for field in fields:
            value = extracted_data.get(field)
            if value:
                if isinstance(value, str):
                    if value and value != "Not mentioned":
                        filled_count += 1
                elif isinstance(value, (list, dict)):
                    if len(value) > 0:
                        filled_count += 1
        
        return round(filled_count / len(fields), 2)