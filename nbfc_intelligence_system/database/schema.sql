-- ============================================
-- NBFC Intelligence System - Database Schema
-- PostgreSQL 14+
-- ============================================

-- Drop existing tables (for fresh install)
DROP TABLE IF EXISTS validation_log CASCADE;
DROP TABLE IF EXISTS review_queue CASCADE;
DROP TABLE IF EXISTS extraction_history CASCADE;
DROP TABLE IF EXISTS processing_stats CASCADE;
DROP TABLE IF EXISTS nbfc_master CASCADE;

-- ============================================
-- TABLE 1: nbfc_master (Main Data)
-- ============================================
CREATE TABLE nbfc_master (
    -- Primary Key
    id SERIAL PRIMARY KEY,
    
    -- Basic Info
    nbfc_name VARCHAR(255) NOT NULL,
    website_url TEXT NOT NULL,
    source_file VARCHAR(255),
    source_row_number INTEGER,
    
    -- Extracted Data
    description TEXT,
    established_year INTEGER,
    headquarters VARCHAR(255),
    
    -- Lending Focus (JSONB for flexibility)
    lending_focus JSONB DEFAULT '[]'::jsonb,
    
    -- Products (JSONB array)
    products JSONB DEFAULT '[]'::jsonb,
    
    -- Investors/Lenders (JSONB)
    investors JSONB DEFAULT '{}'::jsonb,
    
    -- Quality Metrics
    confidence_score DECIMAL(3,2) DEFAULT 0.00,
    completeness_score DECIMAL(3,2) DEFAULT 0.00,
    needs_review BOOLEAN DEFAULT FALSE,
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_scraped_at TIMESTAMP,
    
    -- Status
    processing_status VARCHAR(50) DEFAULT 'pending',
    error_message TEXT,
    
    -- Metadata
    scraping_time_seconds DECIMAL(6,2),
    extraction_time_seconds DECIMAL(6,2),
    raw_content_length INTEGER,
    
    -- Constraints
    UNIQUE(nbfc_name, website_url)
);

-- ============================================
-- TABLE 2: extraction_history (Audit Trail)
-- ============================================
CREATE TABLE extraction_history (
    id SERIAL PRIMARY KEY,
    nbfc_id INTEGER REFERENCES nbfc_master(id) ON DELETE CASCADE,
    
    -- Extraction Details
    extraction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    llm_model VARCHAR(50),
    prompt_version VARCHAR(20),
    
    -- Raw Data
    raw_content_length INTEGER,
    scraped_pages TEXT[],
    
    -- Results
    extraction_time_seconds DECIMAL(6,2),
    confidence_score DECIMAL(3,2),
    
    -- Full extracted JSON (for debugging)
    raw_extraction JSONB
);

-- ============================================
-- TABLE 3: review_queue (Manual Review)
-- ============================================
CREATE TABLE review_queue (
    id SERIAL PRIMARY KEY,
    nbfc_id INTEGER REFERENCES nbfc_master(id) ON DELETE CASCADE,
    
    -- Review Info
    priority INTEGER DEFAULT 5,
    reason VARCHAR(255),
    confidence_score DECIMAL(3,2),
    
    -- Assignment
    assigned_to VARCHAR(100),
    status VARCHAR(50) DEFAULT 'pending',
    
    -- Timestamps
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP,
    
    -- Notes
    reviewer_notes TEXT,
    
    -- Constraints
    UNIQUE(nbfc_id)
);

-- ============================================
-- TABLE 4: validation_log (Human Corrections)
-- ============================================
CREATE TABLE validation_log (
    id SERIAL PRIMARY KEY,
    nbfc_id INTEGER REFERENCES nbfc_master(id) ON DELETE CASCADE,
    
    -- Validation Details
    field_name VARCHAR(100),
    original_value TEXT,
    corrected_value TEXT,
    
    -- Validator Info
    validated_by VARCHAR(100),
    validated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Feedback
    issue_type VARCHAR(100),
    notes TEXT
);

-- ============================================
-- TABLE 5: processing_stats (System Metrics)
-- ============================================
CREATE TABLE processing_stats (
    id SERIAL PRIMARY KEY,
    
    -- Batch Info
    batch_id VARCHAR(50),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    
    -- Counts
    total_nbfcs INTEGER,
    successful INTEGER,
    failed INTEGER,
    needs_review INTEGER,
    
    -- Performance
    avg_scraping_time DECIMAL(6,2),
    avg_extraction_time DECIMAL(6,2),
    avg_confidence_score DECIMAL(3,2),
    
    -- Errors
    error_summary JSONB
);

-- ============================================
-- INDEXES
-- ============================================

-- nbfc_master indexes
CREATE INDEX idx_nbfc_name ON nbfc_master(nbfc_name);
CREATE INDEX idx_confidence ON nbfc_master(confidence_score);
CREATE INDEX idx_needs_review ON nbfc_master(needs_review);
CREATE INDEX idx_status ON nbfc_master(processing_status);
CREATE INDEX idx_created_at ON nbfc_master(created_at);

-- JSONB GIN indexes for fast JSON queries
CREATE INDEX idx_lending_focus ON nbfc_master USING GIN(lending_focus);
CREATE INDEX idx_products ON nbfc_master USING GIN(products);
CREATE INDEX idx_investors ON nbfc_master USING GIN(investors);

-- Full-text search on description
CREATE INDEX idx_description_search ON nbfc_master USING GIN(to_tsvector('english', description));

-- extraction_history indexes
CREATE INDEX idx_extraction_nbfc ON extraction_history(nbfc_id);
CREATE INDEX idx_extraction_date ON extraction_history(extraction_date);

-- review_queue indexes
CREATE INDEX idx_review_status ON review_queue(status);
CREATE INDEX idx_review_priority ON review_queue(priority);

-- validation_log indexes
CREATE INDEX idx_validation_nbfc ON validation_log(nbfc_id);
CREATE INDEX idx_validation_field ON validation_log(field_name);

-- processing_stats indexes
CREATE INDEX idx_batch_id ON processing_stats(batch_id);
CREATE INDEX idx_start_time ON processing_stats(start_time);

-- ============================================
-- FUNCTIONS
-- ============================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for auto-updating updated_at
CREATE TRIGGER update_nbfc_master_updated_at
    BEFORE UPDATE ON nbfc_master
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- VIEWS (for easier queries)
-- ============================================

-- View: High confidence NBFCs
CREATE VIEW high_confidence_nbfcs AS
SELECT 
    id,
    nbfc_name,
    website_url,
    description,
    lending_focus,
    confidence_score,
    created_at
FROM nbfc_master
WHERE confidence_score >= 0.80
AND processing_status = 'completed';

-- View: NBFCs needing review
CREATE VIEW nbfcs_needing_review AS
SELECT 
    n.id,
    n.nbfc_name,
    n.website_url,
    n.confidence_score,
    r.reason,
    r.priority,
    r.status as review_status
FROM nbfc_master n
LEFT JOIN review_queue r ON n.id = r.nbfc_id
WHERE n.needs_review = TRUE
ORDER BY r.priority ASC, n.confidence_score ASC;

-- View: MSME-focused NBFCs
CREATE VIEW msme_focused_nbfcs AS
SELECT 
    id,
    nbfc_name,
    website_url,
    description,
    lending_focus,
    products,
    confidence_score
FROM nbfc_master
WHERE lending_focus::text LIKE '%MSME%'
AND processing_status = 'completed';

-- ============================================
-- SAMPLE QUERIES (Commented)
-- ============================================

/*
-- Find all NBFCs focused on MSME
SELECT nbfc_name, description, confidence_score
FROM nbfc_master
WHERE lending_focus @> '["MSME"]'::jsonb
AND confidence_score > 0.7;

-- Find NBFCs in specific location
SELECT nbfc_name, headquarters, website_url
FROM nbfc_master
WHERE headquarters ILIKE '%mumbai%';

-- Get average confidence by lending focus
SELECT 
    jsonb_array_elements_text(lending_focus) as focus_area,
    AVG(confidence_score) as avg_confidence,
    COUNT(*) as count
FROM nbfc_master
WHERE processing_status = 'completed'
GROUP BY focus_area;

-- Full-text search in description
SELECT nbfc_name, description
FROM nbfc_master
WHERE to_tsvector('english', description) @@ to_tsquery('english', 'MSME & lending');
*/

-- ============================================
-- INITIAL DATA (Optional)
-- ============================================

-- Insert a test record (optional)
-- INSERT INTO nbfc_master (nbfc_name, website_url, description, processing_status)
-- VALUES ('Test NBFC', 'https://example.com', 'Test record for validation', 'pending');

-- ============================================
-- COMPLETION MESSAGE
-- ============================================
DO $$
BEGIN
    RAISE NOTICE 'Database schema created successfully!';
    RAISE NOTICE 'Tables created: nbfc_master, extraction_history, review_queue, validation_log, processing_stats';
    RAISE NOTICE 'Views created: high_confidence_nbfcs, nbfcs_needing_review, msme_focused_nbfcs';
END $$;