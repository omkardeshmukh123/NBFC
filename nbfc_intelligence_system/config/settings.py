"""
Configuration management for NBFC Intelligence System
Loads settings from environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

class Settings:
    """Application settings"""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / 'data'
    INPUT_DIR = DATA_DIR / 'input'
    OUTPUT_DIR = DATA_DIR / 'output'
    LOGS_DIR = DATA_DIR / 'logs'
    
    # Database
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 5432))
    DB_NAME = os.getenv('DB_NAME', 'nbfc_intelligence')
    DB_USER = os.getenv('DB_USER', 'nbfc_user')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    
    @property
    def DATABASE_URL(self):
        """PostgreSQL connection string"""
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    # Ollama
    OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2:3b')
    LLM_TEMPERATURE = 0.1
    LLM_MAX_TOKENS = 500
    
    # Scraping
    SCRAPE_TIMEOUT = int(os.getenv('SCRAPE_TIMEOUT', 30000))
    WAIT_BETWEEN_REQUESTS = int(os.getenv('WAIT_BETWEEN_REQUESTS', 5))
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 10000))
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    
    # Processing
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', 0.7))
    MAX_PARALLEL_WORKERS = int(os.getenv('MAX_PARALLEL_WORKERS', 10))
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', 50))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', str(LOGS_DIR / 'nbfc_system.log'))
    
    # Prompt version (for tracking)
    PROMPT_VERSION = '1.0.0'
    
    def __init__(self):
        """Ensure directories exist"""
        self.INPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Create global settings instance
settings = Settings()