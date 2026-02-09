"""
Database CRUD operations
"""

from sqlalchemy import select, update, delete, func, and_, or_
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import logging
from typing import List, Dict, Optional

from database.models import NBFCMaster, ExtractionHistory, ReviewQueue, ValidationLog, ProcessingStats
from config.database import get_db_connection

logger = logging.getLogger(__name__)

class NBFCOperations:
    """Database operations for NBFC data"""
    
    @staticmethod
    def create_nbfc(data: Dict) -> Optional[int]:
        """
        Create new NBFC record
        Returns: NBFC ID or None if failed
        """
        try:
            with get_db_connection() as db:
                nbfc = NBFCMaster(**data)
                db.add(nbfc)
                db.commit()
                db.refresh(nbfc)
                logger.info(f"✓ Created NBFC: {data.get('nbfc_name')} (ID: {nbfc.id})")
                return nbfc.id
        except IntegrityError:
            logger.warning(f"⚠ NBFC already exists: {data.get('nbfc_name')}")
            return None
        except Exception as e:
            logger.error(f"✗ Failed to create NBFC: {e}")
            return None
    
    @staticmethod
    def update_nbfc(nbfc_id: int, data: Dict) -> bool:
        """Update NBFC record"""
        try:
            with get_db_connection() as db:
                db.query(NBFCMaster).filter(NBFCMaster.id == nbfc_id).update(data)
                db.commit()
                logger.info(f"✓ Updated NBFC ID: {nbfc_id}")
                return True
        except Exception as e:
            logger.error(f"✗ Failed to update NBFC: {e}")
            return False
    
    @staticmethod
    def get_nbfc_by_id(nbfc_id: int) -> Optional[NBFCMaster]:
        """Get NBFC by ID"""
        try:
            with get_db_connection() as db:
                return db.query(NBFCMaster).filter(NBFCMaster.id == nbfc_id).first()
        except Exception as e:
            logger.error(f"✗ Failed to get NBFC: {e}")
            return None
    
    @staticmethod
    def get_nbfc_by_name_url(nbfc_name: str, website_url: str) -> Optional[NBFCMaster]:
        """Get NBFC by name and URL"""
        try:
            with get_db_connection() as db:
                return db.query(NBFCMaster).filter(
                    and_(
                        NBFCMaster.nbfc_name == nbfc_name,
                        NBFCMaster.website_url == website_url
                    )
                ).first()
        except Exception as e:
            logger.error(f"✗ Failed to get NBFC: {e}")
            return None
    
    @staticmethod
    def get_all_nbfcs(limit: int = None) -> List[NBFCMaster]:
        """Get all NBFCs"""
        try:
            with get_db_connection() as db:
                query = db.query(NBFCMaster).order_by(NBFCMaster.created_at.desc())
                if limit:
                    query = query.limit(limit)
                return query.all()
        except Exception as e:
            logger.error(f"✗ Failed to get NBFCs: {e}")
            return []
    
    @staticmethod
    def get_review_queue() -> List[NBFCMaster]:
        """Get NBFCs needing review"""
        try:
            with get_db_connection() as db:
                return db.query(NBFCMaster).filter(
                    NBFCMaster.needs_review == True
                ).order_by(NBFCMaster.confidence_score.asc()).all()
        except Exception as e:
            logger.error(f"✗ Failed to get review queue: {e}")
            return []
    
    @staticmethod
    def search_nbfcs(search_term: str) -> List[NBFCMaster]:
        """Search NBFCs by name"""
        try:
            with get_db_connection() as db:
                return db.query(NBFCMaster).filter(
                    NBFCMaster.nbfc_name.ilike(f'%{search_term}%')
                ).all()
        except Exception as e:
            logger.error(f"✗ Failed to search NBFCs: {e}")
            return []
    
    @staticmethod
    def get_statistics() -> Dict:
        """Get database statistics"""
        try:
            with get_db_connection() as db:
                total = db.query(func.count(NBFCMaster.id)).scalar()
                needs_review = db.query(func.count(NBFCMaster.id)).filter(
                    NBFCMaster.needs_review == True
                ).scalar()
                avg_confidence = db.query(func.avg(NBFCMaster.confidence_score)).scalar()
                completed = db.query(func.count(NBFCMaster.id)).filter(
                    NBFCMaster.processing_status == 'completed'
                ).scalar()
                
                return {
                    'total': total or 0,
                    'needs_review': needs_review or 0,
                    'avg_confidence': float(avg_confidence) if avg_confidence else 0.0,
                    'completed': completed or 0
                }
        except Exception as e:
            logger.error(f"✗ Failed to get statistics: {e}")
            return {'total': 0, 'needs_review': 0, 'avg_confidence': 0.0, 'completed': 0}
    
    @staticmethod
    def add_to_review_queue(nbfc_id: int, reason: str, confidence_score: float) -> bool:
        """Add NBFC to review queue"""
        try:
            with get_db_connection() as db:
                review = ReviewQueue(
                    nbfc_id=nbfc_id,
                    reason=reason,
                    confidence_score=confidence_score
                )
                db.add(review)
                db.commit()
                logger.info(f"✓ Added to review queue: NBFC ID {nbfc_id}")
                return True
        except IntegrityError:
            logger.warning(f"⚠ NBFC already in review queue: {nbfc_id}")
            return False
        except Exception as e:
            logger.error(f"✗ Failed to add to review queue: {e}")
            return False
    
    @staticmethod
    def log_extraction(nbfc_id: int, extraction_data: Dict) -> bool:
        """Log extraction to history"""
        try:
            with get_db_connection() as db:
                history = ExtractionHistory(
                    nbfc_id=nbfc_id,
                    **extraction_data
                )
                db.add(history)
                db.commit()
                return True
        except Exception as e:
            logger.error(f"✗ Failed to log extraction: {e}")
            return False