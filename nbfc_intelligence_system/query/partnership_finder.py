"""
Partnership Finder - Answer sir's question:
"Which NBFCs should we partner with?"
"""

from typing import List, Dict, Optional
from sqlalchemy import and_, or_, desc
import logging

logger = logging.getLogger(__name__)

class PartnershipFinder:
    """Find NBFCs for partnership opportunities"""
    
    @staticmethod
    def find_msme_partners(
        min_fit_score: int = 7,
        geographic_focus: str = None,
        min_confidence: str = 'medium',
        limit: int = 20
    ) -> List[Dict]:
        """
        Find best MSME lending partners with contact info
        
        Args:
            min_fit_score: Minimum partnership fit score (1-10)
            geographic_focus: Filter by geography (e.g., 'Maharashtra')
            min_confidence: Minimum confidence level ('high', 'medium', 'low')
            limit: Maximum results
            
        Returns:
            List of partner recommendations with contact details
        """
        from models.nbfc_models import NBFC, NBFCBusinessProfile, NBFCContact
        from config.database import get_db_connection
        
        confidence_levels = {
            'high': ['high'],
            'medium': ['high', 'medium'],
            'low': ['high', 'medium', 'low']
        }
        
        try:
            with get_db_connection() as db:
                query = db.query(
                    NBFC.id,
                    NBFC.name,
                    NBFC.website,
                    NBFC.category,
                    NBFC.city,
                    NBFCBusinessProfile.business_summary,
                    NBFCBusinessProfile.primary_focus,
                    NBFCBusinessProfile.customer_segment,
                    NBFCBusinessProfile.geographic_focus,
                    NBFCBusinessProfile.loan_types,
                    NBFCBusinessProfile.typical_loan_size,
                    NBFCBusinessProfile.key_investors,
                    NBFCBusinessProfile.partnership_fit_score,
                    NBFCBusinessProfile.partnership_reasoning,
                    NBFCBusinessProfile.confidence_level,
                    NBFCBusinessProfile.risk_flags
                ).join(
                    NBFCBusinessProfile,
                    NBFC.id == NBFCBusinessProfile.nbfc_id
                ).filter(
                    and_(
                        NBFCBusinessProfile.primary_focus == 'MSME',
                        NBFCBusinessProfile.partnership_fit_score >= min_fit_score,
                        NBFCBusinessProfile.confidence_level.in_(confidence_levels[min_confidence])
                    )
                )
                
                if geographic_focus:
                    query = query.filter(
                        or_(
                            NBFCBusinessProfile.geographic_focus.ilike(f'%{geographic_focus}%'),
                            NBFC.city.ilike(f'%{geographic_focus}%')
                        )
                    )
                
                query = query.order_by(
                    desc(NBFCBusinessProfile.partnership_fit_score)
                ).limit(limit)
                
                results = []
                for row in query.all():
                    nbfc_id = row[0]
                    
                    # Fetch contacts for this NBFC
                    contacts = db.query(NBFCContact).filter(
                        NBFCContact.nbfc_id == nbfc_id
                    ).all()
                    
                    result = {
                        'id': nbfc_id,
                        'name': row[1],
                        'website': row[2],
                        'rbi_category': row[3],
                        'city': row[4],
                        'summary': row[5],
                        'focus': row[6],
                        'customer_segment': row[7],
                        'geography': row[8],
                        'loan_types': row[9],
                        'loan_size': row[10],
                        'investors': row[11],
                        'fit_score': row[12],
                        'reasoning': row[13],
                        'confidence': row[14],
                        'risk_flags': row[15],
                        'contacts': [{
                            'name': c.person_name,
                            'designation': c.designation,
                            'email': c.email or 'Not available on website',
                            'linkedin': c.linkedin_url or 'Not available on website',
                            'availability': c.data_availability,
                            'source': c.source_url
                        } for c in contacts] if contacts else []
                    }
                    
                    results.append(result)
                
                logger.info(f"✓ Found {len(results)} MSME partners")
                return results
                
        except Exception as e:
            logger.error(f"✗ Query failed: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def print_partnership_report(partners: List[Dict]):
        """Print formatted partnership report with contact details"""
        if not partners:
            print("\n⚠️  No partners found matching criteria")
            return
        
        print("\n" + "="*80)
        print("NBFC PARTNERSHIP RECOMMENDATIONS - MSME LENDING")
        print("="*80 + "\n")
        
        for i, p in enumerate(partners, 1):
            print(f"{i}. {p['name']} (Fit Score: {p['fit_score']}/10) [{p['confidence']} confidence]")
            print(f"   Category: {p.get('rbi_category', 'N/A')}")
            print(f"   Summary: {p['summary']}")
            print(f"   Customer Segment: {p.get('customer_segment', 'N/A')}")
            print(f"   Geography: {p.get('geography', 'N/A')}")
            
            loan_types = p.get('loan_types', [])
            if loan_types:
                print(f"   Loan Types: {', '.join(loan_types)}")
            
            print(f"   Loan Size: {p.get('loan_size', 'N/A')}")
            
            investors = p.get('investors', {})
            if isinstance(investors, dict):
                banks = investors.get('banks', [])
                if banks:
                    print(f"   Funders: {', '.join(banks)}")
            
            print(f"   Why Recommend: {p['reasoning'][:150]}...")
            
            risk_flags = p.get('risk_flags', [])
            if risk_flags:
                print(f"   ⚠️  Risk Flags: {', '.join(risk_flags)}")
            
            # NEW: Print contacts
            contacts = p.get('contacts', [])
            if contacts:
                print(f"\n   📞 CONTACTS ({len(contacts)}):")
                for c in contacts:
                    print(f"      • {c['name']} - {c['designation']}")
                    print(f"        Email: {c['email']}")
                    print(f"        LinkedIn: {c['linkedin']}")
                    if c.get('source'):
                        print(f"        Source: {c['source']}")
            else:
                print(f"\n   📞 CONTACTS: Not available on website")
            
            print()


# CLI usage
if __name__ == "__main__":
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    finder = PartnershipFinder()
    
    print("="*80)
    print("PARTNERSHIP FINDER - QUERY INTERFACE")
    print("="*80)
    print("\nSearching for MSME partners...")
    
    # Example query
    partners = finder.find_msme_partners(
        min_fit_score=7,
        geographic_focus=None,  # All India
        min_confidence='medium',
        limit=10
    )
    
    finder.print_partnership_report(partners)
    
    print("\n" + "="*80)
    print(f"Total recommendations: {len(partners)}")
    print("="*80)