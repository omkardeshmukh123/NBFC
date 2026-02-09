"""
Ollama client for LLM inference
"""

import subprocess
import json
import logging
from typing import Optional
from config.settings import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    """Client for interacting with Ollama"""
    
    def __init__(self):
        self.model = settings.OLLAMA_MODEL
        self.temperature = settings.LLM_TEMPERATURE
    
    def generate(self, prompt: str, timeout: int = 90) -> Optional[str]:
        """
        Generate response using Ollama
        
        Args:
            prompt: Input prompt
            timeout: Timeout in seconds
            
        Returns:
            Generated text or None if failed
        """
        try:
            # Prepare command
            cmd = ['ollama', 'run', self.model, prompt]
            
            # Run command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                logger.error(f"Ollama error: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error(f"Ollama timeout (>{timeout}s)")
            return None
        except FileNotFoundError:
            logger.error("Ollama not found. Is it installed and in PATH?")
            return None
        except Exception as e:
            logger.error(f"Ollama error: {str(e)}")
            return None
    
    def test_connection(self) -> bool:
        """Test if Ollama is running and model is available"""
        try:
            response = self.generate("Say 'OK' if you're working.", timeout=10)
            if response:
                logger.info("✓ Ollama connection successful")
                return True
            else:
                logger.error("✗ Ollama not responding")
                return False
        except Exception as e:
            logger.error(f"✗ Ollama connection failed: {e}")
            return False


# Create global Ollama client instance - THIS IS CRITICAL
ollama_client = OllamaClient()