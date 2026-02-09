"""
Database utilities for admin panel
"""

from sqlalchemy import create_engine, func, distinct
from sqlalchemy.orm import sessionmaker
from models.nbfc_models import NBFC, NBFCBusinessProfile, NBFCContact
from config.settings import settings
import pandas as pd

# Create engine
engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)

def get_stats():
    """Get dashboard statistics"""
    session = Session()
    try:
        stats = {
            'total_nbfcs': session.query(NBFC).count(),
            'processed': session.query(NBFC).filter(NBFC.last_scraped_at.isnot(None)).count(),
            'with_profiles': session.query(NBFCBusinessProfile).count(),
            'with_contacts': session.query(distinct(NBFCContact.nbfc_id)).count(),
            'high_confidence': session.query(NBFCBusinessProfile).filter(
                NBFCBusinessProfile.confidence_level == 'high'
            ).count(),
            'need_review': session.query(NBFCBusinessProfile).filter(
                NBFCBusinessProfile.needs_human_review == True
            ).count(),
        }
        return stats
    finally:
        session.close()

def get_nbfc_list(search=None, focus=None, limit=50, offset=0):
    """Get list of NBFCs with profiles"""
    session = Session()
    try:
        query = session.query(
            NBFC.id,
            NBFC.name,
            NBFC.website,
            NBFC.city,
            NBFCBusinessProfile.primary_focus,
            NBFCBusinessProfile.partnership_fit_score,
            NBFCBusinessProfile.confidence_level
        ).outerjoin(NBFCBusinessProfile)
        
        if search:
            query = query.filter(NBFC.name.ilike(f'%{search}%'))
        
        if focus and focus != 'All':
            query = query.filter(NBFCBusinessProfile.primary_focus == focus)
        
        results = query.limit(limit).offset(offset).all()
        
        return [{
            'id': r[0],
            'name': r[1],
            'website': r[2],
            'city': r[3],
            'focus': r[4] or 'N/A',
            'fit_score': r[5] or 0,
            'confidence': r[6] or 'N/A'
        } for r in results]
    finally:
        session.close()

def get_nbfc_detail(nbfc_id):
    """Get detailed NBFC information"""
    session = Session()
    try:
        nbfc = session.query(NBFC).filter(NBFC.id == nbfc_id).first()
        if not nbfc:
            return None
        
        profile = session.query(NBFCBusinessProfile).filter(
            NBFCBusinessProfile.nbfc_id == nbfc_id
        ).first()
        
        contacts = session.query(NBFCContact).filter(
            NBFCContact.nbfc_id == nbfc_id
        ).all()
        
        return {
            'nbfc': nbfc,
            'profile': profile,
            'contacts': contacts
        }
    finally:
        session.close()

def get_review_queue(limit=50):
    """Get items needing review"""
    session = Session()
    try:
        results = session.query(
            NBFC.id,
            NBFC.name,
            NBFCBusinessProfile.confidence_level,
            NBFCBusinessProfile.data_completeness,
            NBFCBusinessProfile.primary_focus
        ).join(NBFCBusinessProfile).filter(
            NBFCBusinessProfile.needs_human_review == True
        ).limit(limit).all()
        
        return [{
            'id': r[0],
            'name': r[1],
            'confidence': r[2],
            'completeness': float(r[3]) if r[3] else 0,
            'focus': r[4]
        } for r in results]
    finally:
        session.close()

def get_focus_distribution():
    """Get lending focus distribution"""
    session = Session()
    try:
        results = session.query(
            NBFCBusinessProfile.primary_focus,
            func.count(NBFCBusinessProfile.id)
        ).group_by(NBFCBusinessProfile.primary_focus).all()
        
        return {r[0] or 'Unknown': r[1] for r in results}
    finally:
        session.close()

def export_to_csv():
    """Export all data to CSV"""
    session = Session()
    try:
        query = """
        SELECT 
            n.name,
            n.website,
            n.city,
            p.primary_focus,
            p.customer_segment,
            p.geographic_focus,
            p.typical_loan_size,
            p.partnership_fit_score,
            p.partnership_reasoning,
            p.confidence_level,
            c.person_name,
            c.designation,
            c.email,
            c.linkedin_url
        FROM nbfcs n
        LEFT JOIN nbfc_business_profile p ON n.id = p.nbfc_id
        LEFT JOIN nbfc_contacts c ON n.id = c.nbfc_id
        ORDER BY p.partnership_fit_score DESC
        """
        
        df = pd.read_sql(query, engine)
        return df
    finally:
        session.close()