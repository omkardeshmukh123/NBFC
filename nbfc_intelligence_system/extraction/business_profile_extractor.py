"""
Business Profile Extractor - THE CORE INTELLIGENCE
Extracts decision-ready business intelligence from NBFC content
"""

import json
import re
import logging
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

BUSINESS_PROFILE_PROMPT = """
You are a business intelligence analyst analyzing an NBFC (Non-Banking Financial Company) in India.

GOAL: Help a lending platform decide if this NBFC is a good partnership candidate for MSME lending.

ANALYZE THE WEBSITE CONTENT BELOW AND EXTRACT:

1. BUSINESS SUMMARY (2-3 clear sentences):
   What does this NBFC do? What makes them unique?

2. PRIMARY LENDING FOCUS (choose ONE):
   Options: MSME, Rural, EV, Consumer, Housing, Gold Loans, Other

3. CUSTOMER SEGMENT:
   Who are their typical customers? Be specific about size/type.

4. GEOGRAPHIC FOCUS:
   Where do they operate? (states, rural/urban, pan-India)

5. LOAN PRODUCTS:
   List the main types of loans they offer

6. TYPICAL LOAN SIZE:
   What's the range? (e.g., ₹5L - ₹2Cr)

7. INTEREST RATE RANGE (if mentioned):
   What rates do they charge?

8. KEY INVESTORS:
   - Banks that fund them
   - Parent company (if any)
   - PE investors (if any)

9. PARTNERSHIP FIT SCORE (1-10):
   Rate this NBFC as a partner for MSME lending:
   - 1-3: Poor fit (wrong focus, too risky)
   - 4-6: Moderate fit (some overlap)
   - 7-10: Excellent fit (strong MSME focus, good reputation)

10. REASONING:
    Why did you give this fit score? Key strengths or concerns?

11. RISK FLAGS:
    Any red flags? (e.g., "Recent RBI penalty", "High NPAs")

12. CONTACT PERSONS - CRITICAL RULES:
    
    ⚠️ DO NOT MAKE UP CONTACT INFORMATION ⚠️
    
    ONLY extract if you see REAL, SPECIFIC names on the website:
    - Look in: About Us, Team, Leadership, Contact Us pages
    - Extract EXACT names as written on website
    - Extract EXACT designations/titles
    - Extract email/LinkedIn ONLY if visible on site
    
    NEVER use example names like:
    - Rajesh Kumar
    - Priya Sharma
    - John Doe
    - Any generic names
    
    If you find REAL contacts:
    {{
      "contacts": [
        {{
          "name": "ACTUAL NAME FROM WEBSITE",
          "designation": "ACTUAL TITLE FROM WEBSITE",
          "email": "ACTUAL EMAIL or null",
          "linkedin": "ACTUAL URL or null",
          "source": "page name"
        }}
      ],
      "contact_availability": "available"
    }}
    
    If NO real contacts found (this is OK):
    {{
      "contacts": [],
      "contact_availability": "not_on_website"
    }}

WEBSITE CONTENT TO ANALYZE:

{content}

IMPORTANT: Return ONLY valid JSON. No preamble, no explanation, just the JSON object.

Expected JSON structure:
{{
  "business_summary": "...",
  "primary_focus": "MSME|Rural|EV|Consumer|Housing|Gold Loans|Other",
  "secondary_focus": "...",
  "customer_segment": "...",
  "geographic_focus": "...",
  "loan_types": ["type1", "type2"],
  "typical_loan_size": "...",
  "interest_rate_range": "...",
  "key_investors": {{
    "banks": ["bank1"],
    "parent_company": "...",
    "pe_investors": ["investor1"]
  }},
  "partnership_fit_score": 7,
  "partnership_reasoning": "...",
  "risk_flags": ["flag1"],
  "contacts": [],
  "contact_availability": "not_on_website"
}}
"""

class BusinessProfileExtractor:
    """Extract business intelligence profile from NBFC content"""
    
    def __init__(self, ollama_client):
        self.ollama = ollama_client
    
    def extract_profile(self, content: str) -> Optional[Dict]:
        """
        Extract business profile using LLM
        
        Args:
            content: Cleaned website content
            
        Returns:
            Dict with business intelligence or None if failed
        """
        logger.info("→ Extracting business intelligence profile...")
        
        if len(content) < 200:
            logger.warning("  ⚠ Content too short for profile extraction")
            return None
        
        # Prepare prompt
        prompt = BUSINESS_PROFILE_PROMPT.format(
            content=content[:8000]  # Limit to 8000 chars for LLM
        )
        
        # Call LLM
        response = self.ollama.generate(prompt, timeout=90)
        
        if not response:
            logger.error("  ✗ LLM failed to respond")
            return None
        
        # Parse JSON response
        profile = self._parse_json_response(response)
        
        if not profile:
            return None
        
        # VALIDATE AND FILTER FAKE CONTACTS - CRITICAL STEP
        if 'contacts' in profile:
            profile = self._filter_fake_contacts(profile)
        
        # Validate required fields
        if not self._validate_profile(profile):
            logger.warning("  ⚠ Profile validation failed")
            return None
        
        # Calculate confidence
        confidence = self._calculate_confidence(profile)
        profile['_confidence'] = confidence
        profile['_confidence_level'] = self._get_confidence_level(confidence)
        
        # Calculate completeness
        completeness = self._calculate_completeness(profile)
        profile['_completeness'] = completeness
        
        fit_score = profile.get('partnership_fit_score', 0)
        logger.info(f"  ✓ Profile extracted (Fit: {fit_score}/10, Confidence: {confidence:.0%})")
        
        return profile
    
    def _filter_fake_contacts(self, profile: Dict) -> Dict:
        """Filter out hallucinated/fake contacts"""
        
        # List of known fake/example names
        banned_names = [
            'rajesh kumar', 'priya sharma', 'john doe', 'jane smith',
            'rahul sharma', 'amit kumar', 'deepak singh', 'test user',
            'example person', 'sample name', 'contact person', 'business head',
            'manager name', 'director name'
        ]
        
        # Banned email patterns
        banned_email_patterns = [
            'rajesh.kumar@',
            'priya.sharma@',
            'example@',
            '@nbfc.com',
            '@company.com',
            '@example.com',
            'contact@nbfc'
        ]
        
        # Banned LinkedIn patterns
        banned_linkedin_patterns = [
            'linkedin.com/in/rajeshkumar',
            'linkedin.com/in/priyasharma',
            'linkedin.com/in/example'
        ]
        
        real_contacts = []
        
        for contact in profile.get('contacts', []):
            name = str(contact.get('name', '')).lower().strip()
            email = str(contact.get('email', '')).lower()
            linkedin = str(contact.get('linkedin', '')).lower()
            
            is_fake = False
            
            # Check if name is in banned list
            if name in banned_names:
                logger.warning(f"  ⚠️  Filtered fake contact name: {contact.get('name')}")
                is_fake = True
            
            # Check if email contains banned patterns
            for pattern in banned_email_patterns:
                if pattern in email:
                    logger.warning(f"  ⚠️  Filtered fake email: {email}")
                    is_fake = True
                    break
            
            # Check if LinkedIn contains banned patterns
            for pattern in banned_linkedin_patterns:
                if pattern in linkedin:
                    logger.warning(f"  ⚠️  Filtered fake LinkedIn: {linkedin}")
                    is_fake = True
                    break
            
            # If passed all checks, add to real contacts
            if not is_fake:
                real_contacts.append(contact)
        
        # Update profile
        profile['contacts'] = real_contacts
        
        if not real_contacts:
            profile['contact_availability'] = 'not_on_website'
            logger.info("  ℹ️  No genuine contacts found on website")
        else:
            logger.info(f"  ✓ Found {len(real_contacts)} genuine contact(s)")
        
        return profile
    
    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """Parse JSON from LLM response"""
        try:
            # Remove markdown code blocks if present
            response = re.sub(r'```json\s*', '', response)
            response = re.sub(r'```\s*', '', response)
            response = response.strip()
            
            # Find JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                return data
            else:
                logger.warning("  ⚠ No JSON found in LLM response")
                return None
                
        except json.JSONDecodeError as e:
            logger.error(f"  ✗ JSON parse error: {e}")
            logger.debug(f"Response was: {response[:200]}...")
            return None
    
    def _validate_profile(self, profile: Dict) -> bool:
        """Validate required fields"""
        required_fields = [
            'business_summary',
            'primary_focus',
            'partnership_fit_score'
        ]
        
        for field in required_fields:
            if not profile.get(field):
                logger.warning(f"  ⚠ Missing required field: {field}")
                return False
        
        # Validate fit score range
        fit_score = profile.get('partnership_fit_score')
        if not isinstance(fit_score, int) or not 1 <= fit_score <= 10:
            logger.warning(f"  ⚠ Invalid fit score: {fit_score}")
            return False
        
        return True
    
    def _calculate_confidence(self, profile: Dict) -> float:
        """
        Calculate confidence score based on data quality
        
        Weights:
        - Business summary: 20%
        - Primary focus: 25%
        - Loan types: 20%
        - Investors: 15%
        - Fit reasoning: 20%
        """
        score = 0.0
        
        # Business summary (20%)
        summary = profile.get('business_summary', '')
        if summary and len(summary) > 50:
            score += 0.20
        
        # Primary focus (25%)
        valid_focuses = ['MSME', 'Rural', 'EV', 'Consumer', 'Housing', 'Gold Loans', 'Other']
        if profile.get('primary_focus') in valid_focuses:
            score += 0.25
        
        # Loan types (20%)
        loan_types = profile.get('loan_types', [])
        if isinstance(loan_types, list) and len(loan_types) >= 2:
            score += 0.20
        elif isinstance(loan_types, list) and len(loan_types) == 1:
            score += 0.10
        
        # Investors (15%)
        investors = profile.get('key_investors', {})
        has_investors = any([
            investors.get('banks'),
            investors.get('parent_company'),
            investors.get('pe_investors')
        ])
        if has_investors:
            score += 0.15
        
        # Fit score reasoning (20%)
        reasoning = profile.get('partnership_reasoning', '')
        if reasoning and len(reasoning) > 30:
            score += 0.20
        
        return round(score, 2)
    
    def _get_confidence_level(self, confidence: float) -> str:
        """Convert confidence score to level"""
        if confidence >= 0.80:
            return 'high'
        elif confidence >= 0.60:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_completeness(self, profile: Dict) -> float:
        """Calculate data completeness percentage"""
        fields = [
            'business_summary',
            'primary_focus',
            'customer_segment',
            'geographic_focus',
            'loan_types',
            'typical_loan_size',
            'key_investors',
            'partnership_fit_score',
            'partnership_reasoning'
        ]
        
        filled = 0
        for field in fields:
            value = profile.get(field)
            if value:
                if isinstance(value, str) and value:
                    filled += 1
                elif isinstance(value, (list, dict)) and len(value) > 0:
                    filled += 1
                elif isinstance(value, int):
                    filled += 1
        
        return round(filled / len(fields), 2)


# Standalone test
if __name__ == "__main__":
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from extraction.ollama_client import ollama_client
    
    test_content = """
    ABC Finance Limited is a leading NBFC specializing in MSME lending since 2010.
    We provide working capital loans ranging from ₹5 lakh to ₹2 crore to small 
    and medium businesses across Maharashtra and Gujarat. Our primary focus is on 
    tier-2 and tier-3 cities where we serve micro, small and medium enterprises.
    We are backed by HDFC Bank and State Bank of India. 
    Our interest rates range from 14-18% per annum depending on credit profile.
    We have funded over 5,000 MSMEs in the last 3 years.
    """
    
    extractor = BusinessProfileExtractor(ollama_client)
    profile = extractor.extract_profile(test_content)
    
    if profile:
        print("\n" + "="*70)
        print("EXTRACTED BUSINESS PROFILE")
        print("="*70)
        print(json.dumps(profile, indent=2))
    else:
        print("✗ Extraction failed")