"""
Database connection and session management
"""

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=NullPool,  # No connection pooling for simplicity
    echo=False,  # Set to True for SQL query debugging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()

def get_db():
    """
    Get database session
    Usage:
        with get_db() as db:
            # use db session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_connection():
    """Get database session (context manager)"""
    return SessionLocal()

def test_connection():
    """Test database connection"""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("✓ Database connection successful")
        return True
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        return False

def init_database():
    """Initialize database (create tables using SQLAlchemy models)"""
    try:
        # Import all models to register them with Base
        from models.nbfc_models import (
            NBFC,
            FinancialData,
            NewsArticle,
            ComplianceRecord,
            ScrapingLog,
            NBFCBusinessProfile
        )
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        logger.info("✓ Database schema initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False