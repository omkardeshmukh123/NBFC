"""
Test business profile extraction
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import logging
from extraction.business_profile_extractor import BusinessProfileExtractor
from extraction.ollama_client import ollama_client

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

def main():
    print("="*70)
    print("TESTING BUSINESS PROFILE EXTRACTOR")
    print("="*70)
    
    # Test content
    test_content = """
    ABC Finance Limited is a leading Non-Banking Financial Company (NBFC) 
    established in 2010 and headquartered in Mumbai, Maharashtra.
    
    We specialize in providing working capital loans and equipment financing 
    to Micro, Small and Medium Enterprises (MSMEs) across Maharashtra and Gujarat.
    Our primary focus is on small businesses with annual turnover between 
    ₹50 lakhs to ₹5 crores, operating in tier-2 and tier-3 cities.
    
    Our loan products include:
    - Working Capital Loans: ₹5 lakh to ₹2 crore
    - Equipment Finance: ₹10 lakh to ₹3 crore
    - Business Expansion Loans: ₹20 lakh to ₹5 crore
    
    Interest rates range from 14% to 18% per annum depending on credit profile.
    
    We are backed by HDFC Bank and State Bank of India, and are part of 
    ABC Financial Services Group.
    
    Over the past 3 years, we have successfully funded over 5,000 MSMEs 
    with a total disbursement of ₹1,200 crores. Our NPA ratio is maintained 
    at 2.5%, well below industry average.
    
    Contact Us:
    For partnership inquiries, please reach out to:
    - Rajesh Kumar, Head - Partnerships, email: rajesh@abcfinance.com
    - Priya Sharma, VP Business Development, LinkedIn: linkedin.com/in/priyasharma
    """
    
    print("\nTest Content:")
    print("-" * 70)
    print(test_content[:200] + "...\n")
    
    # Test extraction
    print("Testing business profile extraction...")
    print("-" * 70)
    
    extractor = BusinessProfileExtractor(ollama_client)
    profile = extractor.extract_profile(test_content)
    
    if profile:
        print("\n✓ EXTRACTION SUCCESSFUL!\n")
        print("="*70)
        print("EXTRACTED BUSINESS PROFILE")
        print("="*70)
        print(json.dumps(profile, indent=2, ensure_ascii=False))
        
        print("\n" + "="*70)
        print("KEY METRICS:")
        print("="*70)
        print(f"Partnership Fit Score: {profile.get('partnership_fit_score', 0)}/10")
        print(f"Confidence Level: {profile.get('_confidence_level', 'N/A')}")
        print(f"Confidence Score: {profile.get('_confidence', 0):.0%}")
        print(f"Completeness: {profile.get('_completeness', 0):.0%}")
        
        # Show contacts
        contacts = profile.get('contacts', [])
        if contacts:
            print(f"\nContacts Found: {len(contacts)}")
            for c in contacts:
                print(f"  • {c.get('name')} - {c.get('designation')}")
                print(f"    Email: {c.get('email', 'N/A')}")
        else:
            print(f"\nContacts: {profile.get('contact_availability', 'not_on_website')}")
        
        print("\n✓ Test passed!")
    else:
        print("\n✗ EXTRACTION FAILED!")
        print("Check if Ollama is running: ollama serve")

if __name__ == "__main__":
    main()