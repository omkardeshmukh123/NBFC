"""
Main processing pipeline
"""

import logging
import time
from typing import Dict, Optional
from datetime import datetime

from scraping.playwright_scraper import scraper
from scraping.content_cleaner import cleaner
from scraping.web_search import web_search
# from database.operations import NBFCOperations  # Not needed
from config.settings import settings

logger = logging.getLogger(__name__)

class ProcessingPipeline:
    """End-to-end processing pipeline for NBFC data extraction"""
    
    def __init__(self):
     pass  # No initialization needed
    
    def process_nbfc(self, nbfc_data: Dict) -> bool:
        """
        Process single NBFC - NOW WITH BUSINESS INTELLIGENCE
        """
        from extraction.business_profile_extractor import BusinessProfileExtractor
        from models.nbfc_models import NBFCBusinessProfile
        from extraction.ollama_client import ollama_client
        
        nbfc_name = nbfc_data['name']
        nbfc_url = nbfc_data.get('url')
        row_index = nbfc_data.get('row_index', '')
        source_file = nbfc_data.get('source_file', '')
        
        logger.info(f"\n{'#'*70}")
        logger.info(f"# PROCESSING: {nbfc_name}")
        if row_index:
            logger.info(f"# Row: {row_index} | File: {source_file}")
        logger.info(f"{'#'*70}")
        
        start_time = time.time()
        
        try:
            # Step 1: Get URL if needed
            if not nbfc_url:
                logger.info("→ No URL provided, searching...")
                nbfc_url = web_search.search_nbfc_website(nbfc_name)
                
                if not nbfc_url:
                    logger.error("✗ Could not find website")
                    self._save_failed_nbfc(nbfc_data, "Website not found")
                    return False
            
            # Step 2: Scrape website
            logger.info("→ Scraping website...")
            scrape_start = time.time()
            scraped_result = scraper.scrape_nbfc(nbfc_url)
            scrape_time = time.time() - scrape_start
            
            if not scraped_result or not scraped_result.get('success'):
                logger.error("✗ Scraping failed")
                self._save_failed_nbfc(nbfc_data, "Scraping failed", nbfc_url)
                return False
            
            # Step 3: Clean content
            logger.info("→ Cleaning content...")
            clean_content = cleaner.clean_multiple_pages(scraped_result['content'])
            
            if len(clean_content) < 200:
                logger.error("✗ Insufficient content")
                self._save_failed_nbfc(nbfc_data, "Insufficient content", nbfc_url)
                return False
            
            # Step 4: Extract BUSINESS PROFILE
            logger.info("→ Extracting business intelligence...")
            extract_start = time.time()
            profile_extractor = BusinessProfileExtractor(ollama_client)
            business_profile = profile_extractor.extract_profile(clean_content)
            extract_time = time.time() - extract_start
            
            if not business_profile:
                logger.error("✗ Business profile extraction failed")
                self._save_failed_nbfc(nbfc_data, "Profile extraction failed", nbfc_url)
                return False
            
            # Step 5: Save to database
            logger.info("→ Saving to database...")
            nbfc_id = self._save_nbfc_master(nbfc_data, nbfc_url)
            
            if not nbfc_id:
                logger.error("✗ Failed to save NBFC master")
                return False
            
            # Save business profile
            self._save_business_profile(nbfc_id, business_profile, scraped_result, clean_content)
            
            # Step 6: Print summary
            self._print_business_summary(business_profile)
            
            total_time = time.time() - start_time
            logger.info(f"\n✓ Total time: {total_time:.1f}s (scrape: {scrape_time:.1f}s, extract: {extract_time:.1f}s)")
            
            return True
            
        except Exception as e:
            logger.error(f"✗ Processing error: {e}", exc_info=True)
            self._save_failed_nbfc(nbfc_data, str(e), nbfc_url)
            return False
    
    def _save_nbfc_master(self, nbfc_data: Dict, url: str) -> Optional[int]:
        """Save or update NBFC master record"""
        try:
            from models.nbfc_models import NBFC
            from config.database import get_db_connection
            
            with get_db_connection() as db:
                # Check if exists by name
                existing = db.query(NBFC).filter(NBFC.name == nbfc_data['name']).first()
                
                if existing:
                    # Update URL and metadata
                    existing.website = url
                    existing.last_scraped_at = datetime.now()
                    db.commit()
                    logger.info(f"  ✓ Updated existing NBFC (ID: {existing.id})")
                    return existing.id
                else:
                    # Create new NBFC
                    nbfc = NBFC(
                        name=nbfc_data['name'],
                        registration_number=nbfc_data.get('registration_number', f"TEMP-{int(time.time())}"),
                        website=url,
                        is_active=True,
                        last_scraped_at=datetime.now()
                    )
                    db.add(nbfc)
                    db.commit()
                    db.refresh(nbfc)
                    logger.info(f"  ✓ Created new NBFC (ID: {nbfc.id})")
                    return nbfc.id
                    
        except Exception as e:
            logger.error(f"  ✗ Failed to save NBFC master: {e}")
            return None
    
    def _save_business_profile(self, nbfc_id: int, profile: Dict, scraped_result: Dict, clean_content: str):
        """Save business profile to database"""
        from models.nbfc_models import NBFCBusinessProfile, NBFCContact
        from config.database import get_db_connection
        
        try:
            with get_db_connection() as db:
                # Check if exists
                existing = db.query(NBFCBusinessProfile).filter(
                    NBFCBusinessProfile.nbfc_id == nbfc_id
                ).first()
                
                profile_data = {
                    'nbfc_id': nbfc_id,
                    'business_summary': profile.get('business_summary'),
                    'primary_focus': profile.get('primary_focus'),
                    'secondary_focus': profile.get('secondary_focus'),
                    'customer_segment': profile.get('customer_segment'),
                    'geographic_focus': profile.get('geographic_focus'),
                    'loan_types': profile.get('loan_types', []),
                    'typical_loan_size': profile.get('typical_loan_size'),
                    'interest_rate_range': profile.get('interest_rate_range'),
                    'key_investors': profile.get('key_investors', {}),
                    'parent_company': profile.get('key_investors', {}).get('parent_company') if isinstance(profile.get('key_investors'), dict) else None,
                    'partnership_fit_score': profile.get('partnership_fit_score'),
                    'partnership_reasoning': profile.get('partnership_reasoning'),
                    'risk_flags': profile.get('risk_flags', []),
                    'confidence_level': profile.get('_confidence_level', 'low'),
                    'data_completeness': profile.get('_completeness', 0.0),
                    'needs_human_review': profile.get('_confidence', 0) < 0.7,
                    'source_urls': scraped_result.get('scraped_pages', []),
                    'llm_model': settings.OLLAMA_MODEL,
                    'prompt_version': '1.0',
                    'extraction_date': datetime.now()
                }
                
                if existing:
                    # Update existing
                    for key, value in profile_data.items():
                        if key != 'nbfc_id':
                            setattr(existing, key, value)
                    logger.info("  ✓ Updated existing business profile")
                else:
                    # Create new
                    bp = NBFCBusinessProfile(**profile_data)
                    db.add(bp)
                    logger.info("  ✓ Created new business profile")
                
                db.commit()
                
                # Save contact persons
                contacts = profile.get('contacts', [])
                if contacts:
                    self._save_contacts(db, nbfc_id, contacts)
                    db.commit()
                elif profile.get('contact_availability') == 'not_on_website':
                    logger.info("  ⚠ No contacts found on website")
                
        except Exception as e:
            logger.error(f"  ✗ Failed to save business profile: {e}")
            raise
    
    def _save_contacts(self, db, nbfc_id: int, contacts: list):
        """Save contact persons for NBFC"""
        from models.nbfc_models import NBFCContact
        
        try:
            # Delete existing contacts for this NBFC
            db.query(NBFCContact).filter(NBFCContact.nbfc_id == nbfc_id).delete()
            
            # Add new contacts
            saved_count = 0
            for contact in contacts:
                if not contact.get('name'):
                    continue
                
                # Determine data availability
                email = contact.get('email', '')
                linkedin = contact.get('linkedin', '')
                
                if 'not available' in email.lower() or 'not available' in linkedin.lower():
                    availability = 'partial'
                elif not email and not linkedin:
                    availability = 'not_on_website'
                else:
                    availability = 'available'
                
                # Calculate confidence
                confidence = 0.5
                if email and '@' in email and 'not available' not in email.lower():
                    confidence += 0.3
                if linkedin and 'linkedin.com' in linkedin and 'not available' not in linkedin.lower():
                    confidence += 0.2
                
                nbfc_contact = NBFCContact(
                    nbfc_id=nbfc_id,
                    person_name=contact.get('name'),
                    designation=contact.get('designation'),
                    email=email if email and 'not available' not in email.lower() else None,
                    linkedin_url=linkedin if linkedin and 'not available' not in linkedin.lower() else None,
                    source_type='website',
                    source_url=contact.get('source', 'Unknown page'),
                    data_availability=availability,
                    confidence_score=confidence,
                    extracted_by='llm'
                )
                
                db.add(nbfc_contact)
                saved_count += 1
            
            if saved_count > 0:
                logger.info(f"  ✓ Saved {saved_count} contact(s)")
            
        except Exception as e:
            logger.error(f"  ⚠ Failed to save contacts: {e}")
    
    def _print_business_summary(self, profile: Dict):
        """Print business intelligence summary"""
        logger.info(f"\n{'='*70}")
        logger.info("BUSINESS INTELLIGENCE SUMMARY")
        logger.info(f"{'='*70}")
        logger.info(f"Summary: {profile.get('business_summary', 'N/A')[:120]}...")
        logger.info(f"Primary Focus: {profile.get('primary_focus', 'N/A')}")
        logger.info(f"Customer Segment: {profile.get('customer_segment', 'N/A')}")
        logger.info(f"Geographic Focus: {profile.get('geographic_focus', 'N/A')}")
        
        loan_types = profile.get('loan_types', [])
        if loan_types:
            logger.info(f"Loan Types: {', '.join(loan_types)}")
        
        logger.info(f"Loan Size: {profile.get('typical_loan_size', 'N/A')}")
        logger.info(f"Partnership Fit Score: {profile.get('partnership_fit_score', 0)}/10")
        logger.info(f"Reasoning: {profile.get('partnership_reasoning', 'N/A')[:100]}...")
        
        # Print contacts
        contacts = profile.get('contacts', [])
        if contacts:
            logger.info(f"Contacts Found: {len(contacts)}")
            for contact in contacts[:2]:
                logger.info(f"  • {contact.get('name')} - {contact.get('designation')}")
        else:
            logger.info(f"Contacts: Not available on website")
        
        logger.info(f"Confidence: {profile.get('_confidence', 0):.0%} ({profile.get('_confidence_level', 'N/A')})")
        logger.info(f"{'='*70}")
    
    def _save_failed_nbfc(self, nbfc_data: Dict, error_message: str, url: str = None):
        """Save failed NBFC to database"""
        try:
            from models.nbfc_models import NBFC
            from config.database import get_db_connection
            
            with get_db_connection() as db:
                # Check if exists
                existing = db.query(NBFC).filter(NBFC.name == nbfc_data['name']).first()
                
                if existing:
                    existing.status = 'Failed'
                    db.commit()
                else:
                    # Create with failed status
                    nbfc = NBFC(
                        name=nbfc_data['name'],
                        registration_number=f"TEMP-{int(time.time())}",
                        website=url or 'Not found',
                        status='Failed',
                        is_active=False
                    )
                    db.add(nbfc)
                    db.commit()
                    
        except Exception as e:
            logger.debug(f"Could not save failed NBFC: {e}")


# Create global pipeline instance
pipeline = ProcessingPipeline()