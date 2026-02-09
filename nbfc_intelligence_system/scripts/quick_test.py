"""
Quick test of the entire pipeline on a single NBFC
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import logging

# Setup logging first
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    print("="*70)
    print("QUICK PIPELINE TEST")
    print("="*70)
    
    # Test NBFC
    test_nbfc = {
        'name': 'Bajaj Finance',
        'url': 'https://www.bajajfinserv.in',
        'row_index': 1,
        'source_file': 'test.csv'
    }
    
    print(f"\nTesting with: {test_nbfc['name']}")
    print(f"URL: {test_nbfc['url']}")
    
    confirm = input("\nContinue? (y/n): ").lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    # Import pipeline after logging is configured
    try:
        from processing.pipeline import pipeline
    except Exception as e:
        print(f"\n✗ Failed to import pipeline: {e}")
        print("\nTroubleshooting:")
        print("1. Check if all dependencies are installed")
        print("2. Verify database connection in .env")
        print("3. Make sure Ollama is running: ollama serve")
        import traceback
        traceback.print_exc()
        return
    
    # Process
    print("\n" + "-"*70)
    print("STARTING PIPELINE TEST")
    print("-"*70 + "\n")
    
    try:
        success = pipeline.process_nbfc(test_nbfc)
        
        print("\n" + "-"*70)
        
        if success:
            print("✓ TEST SUCCESSFUL!")
            print("-"*70)
            print("\nThe pipeline is working correctly.")
            print("\nWhat was tested:")
            print("  ✓ Web scraping")
            print("  ✓ Content cleaning")
            print("  ✓ Business intelligence extraction")
            print("  ✓ Contact person extraction")
            print("  ✓ Database storage")
            print("\nNext steps:")
            print("  1. Check database: SELECT * FROM nbfcs;")
            print("  2. View profile: SELECT * FROM nbfc_business_profile;")
            print("  3. View contacts: SELECT * FROM nbfc_contacts;")
            print("  4. Process your CSV: python cli/interactive_menu.py")
        else:
            print("✗ TEST FAILED!")
            print("-"*70)
            print("\nPlease check the logs above for errors.")
            print("\nCommon issues:")
            print("  • Ollama not running (run: ollama serve)")
            print("  • Database connection failed (check .env)")
            print("  • Website blocking scraper")
            
    except Exception as e:
        print("\n" + "="*70)
        print("✗ PIPELINE ERROR!")
        print("="*70)
        print(f"\nError: {e}")
        print("\nFull traceback:")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()