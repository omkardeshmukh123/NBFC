"""
SQLAlchemy ORM models for NBFC Intelligence System
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON, DECIMAL, TIMESTAMP, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from config.database import Base


class NBFC(Base):
    """NBFC Company Information"""
    __tablename__ = "nbfcs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    registration_number = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(50))
    subcategory = Column(String(100))
    rbi_registration_date = Column(DateTime)
    incorporation_date = Column(DateTime)
    
    # Contact Information
    registered_address = Column(Text)
    corporate_address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    pincode = Column(String(20))
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    website = Column(String(255))
    
    # Financial Highlights
    assets_under_management = Column(Float)
    net_worth = Column(Float)
    credit_rating = Column(String(20))
    
    # Status
    is_active = Column(Boolean, default=True)
    status = Column(String(50))
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_scraped_at = Column(DateTime(timezone=True))
    
    # Relationships
    financial_data = relationship("FinancialData", back_populates="nbfc", cascade="all, delete-orphan")
    news_articles = relationship("NewsArticle", back_populates="nbfc", cascade="all, delete-orphan")
    compliance_records = relationship("ComplianceRecord", back_populates="nbfc", cascade="all, delete-orphan")
    business_profile = relationship("NBFCBusinessProfile", back_populates="nbfc", uselist=False, cascade="all, delete-orphan")
    contacts = relationship("NBFCContact", back_populates="nbfc", cascade="all, delete-orphan")
    def __repr__(self):
        return f"<NBFC(id={self.id}, name='{self.name}', reg_no='{self.registration_number}')>"


class FinancialData(Base):
    """Financial statements and metrics"""
    __tablename__ = "financial_data"
    
    id = Column(Integer, primary_key=True, index=True)
    nbfc_id = Column(Integer, ForeignKey('nbfcs.id', ondelete='CASCADE'), nullable=False, index=True)
    
    fiscal_year = Column(String(10), nullable=False)
    quarter = Column(String(10))
    reporting_date = Column(DateTime)
    
    total_income = Column(Float)
    interest_income = Column(Float)
    fee_income = Column(Float)
    other_income = Column(Float)
    total_expenses = Column(Float)
    interest_expense = Column(Float)
    operating_expenses = Column(Float)
    provision_for_bad_debts = Column(Float)
    profit_before_tax = Column(Float)
    profit_after_tax = Column(Float)
    
    total_assets = Column(Float)
    loans_and_advances = Column(Float)
    investments = Column(Float)
    cash_and_bank_balance = Column(Float)
    total_liabilities = Column(Float)
    borrowings = Column(Float)
    deposits = Column(Float)
    net_worth = Column(Float)
    share_capital = Column(Float)
    reserves = Column(Float)
    
    capital_adequacy_ratio = Column(Float)
    npa_ratio = Column(Float)
    gross_npa = Column(Float)
    net_npa = Column(Float)
    return_on_assets = Column(Float)
    return_on_equity = Column(Float)
    debt_to_equity_ratio = Column(Float)
    
    source = Column(String(255))
    source_url = Column(String(1000))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    nbfc = relationship("NBFC", back_populates="financial_data")
    
    def __repr__(self):
        return f"<FinancialData(nbfc_id={self.nbfc_id}, fy={self.fiscal_year})>"


class NewsArticle(Base):
    """News articles and media coverage"""
    __tablename__ = "news_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    nbfc_id = Column(Integer, ForeignKey('nbfcs.id', ondelete='CASCADE'), index=True)
    
    title = Column(String(500), nullable=False)
    content = Column(Text)
    summary = Column(Text)
    author = Column(String(255))
    source = Column(String(255))
    url = Column(String(1000), unique=True, index=True)
    
    published_date = Column(DateTime, index=True)
    scraped_date = Column(DateTime, server_default=func.now())
    
    sentiment_score = Column(Float)
    sentiment_label = Column(String(20))
    relevance_score = Column(Float)
    category = Column(String(100))
    tags = Column(JSON)
    
    language = Column(String(10), default='en')
    word_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    nbfc = relationship("NBFC", back_populates="news_articles")
    
    def __repr__(self):
        return f"<NewsArticle(id={self.id}, title='{self.title[:50]}...')>"


class ComplianceRecord(Base):
    """RBI compliance and regulatory actions"""
    __tablename__ = "compliance_records"
    
    id = Column(Integer, primary_key=True, index=True)
    nbfc_id = Column(Integer, ForeignKey('nbfcs.id', ondelete='CASCADE'), nullable=False, index=True)
    
    compliance_type = Column(String(100))
    category = Column(String(100))
    description = Column(Text)
    regulation_reference = Column(String(255))
    
    incident_date = Column(DateTime)
    reported_date = Column(DateTime)
    resolution_date = Column(DateTime)
    
    penalty_amount = Column(Float)
    status = Column(String(50))
    severity = Column(String(20))
    
    source = Column(String(255))
    source_url = Column(String(1000))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    nbfc = relationship("NBFC", back_populates="compliance_records")
    
    def __repr__(self):
        return f"<ComplianceRecord(nbfc_id={self.nbfc_id}, type='{self.compliance_type}')>"


class ScrapingLog(Base):
    """Track scraping activities"""
    __tablename__ = "scraping_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(100), nullable=False)
    url = Column(String(1000))
    status = Column(String(50))
    records_scraped = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Float)
    
    def __repr__(self):
        return f"<ScrapingLog(source='{self.source}', status='{self.status}')>"


class NBFCBusinessProfile(Base):
    """Business Intelligence Profile - Core output table"""
    __tablename__ = 'nbfc_business_profile'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nbfc_id = Column(Integer, ForeignKey('nbfcs.id', ondelete='CASCADE'), unique=True, nullable=False, index=True)
    
    business_summary = Column(Text)
    
    primary_focus = Column(String(50), index=True)
    secondary_focus = Column(String(50))
    customer_segment = Column(String(100))
    geographic_focus = Column(String(100))
    
    loan_types = Column(JSONB, default=list)
    typical_loan_size = Column(String(50))
    interest_rate_range = Column(String(50))
    
    key_investors = Column(JSONB, default=dict)
    parent_company = Column(String(255))
    
    partnership_fit_score = Column(Integer, index=True)
    partnership_reasoning = Column(Text)
    risk_flags = Column(JSONB, default=list)
    
    confidence_level = Column(String(20), index=True)
    data_completeness = Column(DECIMAL(3, 2))
    needs_human_review = Column(Boolean, default=False, index=True)
    
    source_urls = Column(ARRAY(Text))
    llm_model = Column(String(50))
    prompt_version = Column(String(20))
    extraction_date = Column(TIMESTAMP)
    
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    nbfc = relationship("NBFC", back_populates="business_profile")
    
    def __repr__(self):
        return f"<NBFCBusinessProfile(nbfc_id={self.nbfc_id}, focus='{self.primary_focus}')>"


class NBFCContact(Base):
    """Contact persons at NBFCs for partnerships"""
    __tablename__ = 'nbfc_contacts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nbfc_id = Column(Integer, ForeignKey('nbfcs.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Person Details
    person_name = Column(String(255))
    designation = Column(String(255), index=True)
    department = Column(String(100))
    
    # Contact Information
    email = Column(String(255), index=True)
    phone = Column(String(50))
    linkedin_url = Column(String(500))
    
    # Source Information
    source_type = Column(String(50))
    source_url = Column(Text)
    data_availability = Column(String(50), default='available')
    
    # Verification
    verified = Column(Boolean, default=False)
    verification_date = Column(DateTime)
    confidence_score = Column(DECIMAL(3, 2))
    
    # Notes
    notes = Column(Text)
    
    # Metadata
    extracted_by = Column(String(50))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    nbfc = relationship("NBFC", back_populates="contacts")
    
    def __repr__(self):
        return f"<NBFCContact(nbfc_id={self.nbfc_id}, name='{self.person_name}', designation='{self.designation}')>"