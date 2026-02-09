-- Migration: Add business intelligence profile table
-- This is the core output table for partnership decisions

CREATE TABLE IF NOT EXISTS nbfc_business_profile (
    id SERIAL PRIMARY KEY,
    nbfc_id INTEGER REFERENCES nbfc_master(id) ON DELETE CASCADE UNIQUE,
    
    -- CORE INTELLIGENCE (LLM Generated)
    business_summary TEXT,
    
    -- LENDING FOCUS (What sir asked for)
    primary_focus VARCHAR(50),          -- MSME / Rural / EV / Consumer / Housing
    secondary_focus VARCHAR(50),
    customer_segment VARCHAR(100),      -- "Micro enterprises" / "Small businesses"
    geographic_focus VARCHAR(100),      -- "Rural Maharashtra" / "Pan-India urban"
    
    -- PRODUCTS (Structured)
    loan_types JSONB DEFAULT '[]'::jsonb,
    typical_loan_size VARCHAR(50),      -- "₹5L - ₹2Cr"
    interest_rate_range VARCHAR(50),    -- "12-18% p.a."
    
    -- INVESTORS (Who funds them)
    key_investors JSONB DEFAULT '{}'::jsonb,
    parent_company VARCHAR(255),
    
    -- PARTNERSHIP SCORING (LLM Generated) 🔥
    partnership_fit_score INTEGER,      -- 1-10
    partnership_reasoning TEXT,
    risk_flags JSONB DEFAULT '[]'::jsonb,
    
    -- QUALITY METRICS
    confidence_level VARCHAR(20),       -- high / medium / low
    data_completeness DECIMAL(3,2),
    needs_human_review BOOLEAN DEFAULT FALSE,
    
    -- EXTRACTION METADATA
    source_urls TEXT[],
    llm_model VARCHAR(50),
    prompt_version VARCHAR(20),
    extraction_date TIMESTAMP,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for fast queries
CREATE INDEX idx_profile_nbfc ON nbfc_business_profile(nbfc_id);
CREATE INDEX idx_profile_focus ON nbfc_business_profile(primary_focus);
CREATE INDEX idx_profile_fit_score ON nbfc_business_profile(partnership_fit_score DESC);
CREATE INDEX idx_profile_confidence ON nbfc_business_profile(confidence_level);
CREATE INDEX idx_profile_needs_review ON nbfc_business_profile(needs_human_review);

-- JSONB indexes
CREATE INDEX idx_profile_loan_types ON nbfc_business_profile USING GIN(loan_types);
CREATE INDEX idx_profile_investors ON nbfc_business_profile USING GIN(key_investors);

-- View for high-fit MSME partners
CREATE OR REPLACE VIEW high_fit_msme_partners AS
SELECT 
    n.nbfc_name,
    n.website_url,
    n.rbi_category,
    p.business_summary,
    p.customer_segment,
    p.geographic_focus,
    p.loan_types,
    p.partnership_fit_score,
    p.partnership_reasoning,
    p.key_investors,
    p.confidence_level
FROM nbfc_master n
JOIN nbfc_business_profile p ON n.id = p.nbfc_id
WHERE p.primary_focus = 'MSME'
  AND p.partnership_fit_score >= 7
  AND p.confidence_level IN ('high', 'medium')
ORDER BY p.partnership_fit_score DESC;

-- Success message
DO $$
BEGIN
    RAISE NOTICE '✓ Business profile table created successfully!';
END $$;