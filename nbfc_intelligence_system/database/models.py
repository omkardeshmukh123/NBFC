"""
SQLAlchemy ORM models
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DECIMAL, TIMESTAMP, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from config.database import Base

class NBFCMaster(Base):
    """Main NBFC data table"""
    __tablename__ = 'nbfc_master'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Basic Info
    nbfc_name = Column(String(255), nullable=False)
    website_url = Column(Text, nullable=False)
    source_file = Column(String(255))
    source_row_number = Column(Integer)
    
    # Extracted Data
    description = Column(Text)
    established_year = Column(Integer)
    headquarters = Column(String(255))
    
    # JSONB fields
    lending_focus = Column(JSONB, default=[])
    products = Column(JSONB, default=[])
    investors = Column(JSONB, default={})
    
    # Quality Metrics
    confidence_score = Column(DECIMAL(3, 2), default=0.00)
    completeness_score = Column(DECIMAL(3, 2), default=0.00)
    needs_review = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    last_scraped_at = Column(TIMESTAMP)
    
    # Status
    processing_status = Column(String(50), default='pending')
    error_message = Column(Text)
    
    # Metadata
    scraping_time_seconds = Column(DECIMAL(6, 2))
    extraction_time_seconds = Column(DECIMAL(6, 2))
    raw_content_length = Column(Integer)

class ExtractionHistory(Base):
    """Audit trail for extractions"""
    __tablename__ = 'extraction_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nbfc_id = Column(Integer, ForeignKey('nbfc_master.id', ondelete='CASCADE'))
    
    extraction_date = Column(TIMESTAMP, server_default=func.now())
    llm_model = Column(String(50))
    prompt_version = Column(String(20))
    
    raw_content_length = Column(Integer)
    scraped_pages = Column(ARRAY(Text))
    
    extraction_time_seconds = Column(DECIMAL(6, 2))
    confidence_score = Column(DECIMAL(3, 2))
    
    raw_extraction = Column(JSONB)

class ReviewQueue(Base):
    """Manual review queue"""
    __tablename__ = 'review_queue'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nbfc_id = Column(Integer, ForeignKey('nbfc_master.id', ondelete='CASCADE'), unique=True)
    
    priority = Column(Integer, default=5)
    reason = Column(String(255))
    confidence_score = Column(DECIMAL(3, 2))
    
    assigned_to = Column(String(100))
    status = Column(String(50), default='pending')
    
    added_at = Column(TIMESTAMP, server_default=func.now())
    reviewed_at = Column(TIMESTAMP)
    
    reviewer_notes = Column(Text)

class ValidationLog(Base):
    """Human validation corrections"""
    __tablename__ = 'validation_log'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nbfc_id = Column(Integer, ForeignKey('nbfc_master.id', ondelete='CASCADE'))
    
    field_name = Column(String(100))
    original_value = Column(Text)
    corrected_value = Column(Text)
    
    validated_by = Column(String(100))
    validated_at = Column(TIMESTAMP, server_default=func.now())
    
    issue_type = Column(String(100))
    notes = Column(Text)

class ProcessingStats(Base):
    """System metrics"""
    __tablename__ = 'processing_stats'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    batch_id = Column(String(50))
    start_time = Column(TIMESTAMP)
    end_time = Column(TIMESTAMP)
    
    total_nbfcs = Column(Integer)
    successful = Column(Integer)
    failed = Column(Integer)
    needs_review = Column(Integer)
    
    avg_scraping_time = Column(DECIMAL(6, 2))
    avg_extraction_time = Column(DECIMAL(6, 2))
    avg_confidence_score = Column(DECIMAL(3, 2))
    
    error_summary = Column(JSONB)