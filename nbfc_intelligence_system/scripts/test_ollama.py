"""
Test Ollama installation and model
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from extraction.ollama_client import ollama_client
from config.settings import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    print("="*70)
    print("OLLAMA CONNECTION TEST")
    print("="*70)
    
    print(f"\nModel: {settings.OLLAMA_MODEL}")
    print(f"Host: {settings.OLLAMA_HOST}")
    
    print("\n" + "-"*70)
    print("Testing connection...")
    print("-"*70)
    
    if ollama_client.test_connection():
        print("\n✓ Ollama is working!")
        
        # Test extraction
        print("\n" + "-"*70)
        print("Testing extraction...")
        print("-"*70)
        
        test_prompt = """
Extract company info from this text:
"ABC Finance is a leading NBFC established in 2010, headquartered in Mumbai. We specialize in MSME lending."

Respond in JSON:
{
  "name": "...",
  "year": "...",
  "location": "...",
  "focus": "..."
}
"""
        
        response = ollama_client.generate(test_prompt, timeout=30)
        
        if response:
            print(f"\nResponse:\n{response}")
            print("\n✓ Extraction test successful!")
        else:
            print("\n✗ Extraction test failed!")
    else:
        print("\n✗ Ollama connection failed!")
        print("\nTroubleshooting:")
        print("1. Check if Ollama is running: ollama serve")
        print("2. Check if model is installed: ollama list")
        print(f"3. Pull model if needed: ollama pull {settings.OLLAMA_MODEL}")

if __name__ == "__main__":
    main()