"""
Test database models and CRUD operations
"""

import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from datetime import datetime
from config.database import SessionLocal
from models import NBFC, FinancialData, NewsArticle


def test_crud():
    """Test Create, Read, Update, Delete operations"""
    db = SessionLocal()
    
    try:
        # CREATE
        print("Creating test NBFC...")
        nbfc = NBFC(
            name="Test NBFC Limited",
            registration_number="N-14.12345",
            category="Asset Finance Company",
            rbi_registration_date=datetime(2020, 1, 1),
            contact_email="info@testnbfc.com",
            website="https://testnbfc.com",
            is_active=True
        )
        db.add(nbfc)
        db.commit()
        db.refresh(nbfc)
        print(f"✓ Created NBFC with ID: {nbfc.id}")
        
        # READ
        print("\nReading NBFC...")
        found = db.query(NBFC).filter(NBFC.id == nbfc.id).first()
        print(f"✓ Found: {found.name}")
        
        # UPDATE
        print("\nUpdating NBFC...")
        found.assets_under_management = 5000000000.0
        db.commit()
        print(f"✓ Updated AUM to: {found.assets_under_management}")
        
        # Add related financial data
        print("\nAdding financial data...")
        financial = FinancialData(
            nbfc_id=nbfc.id,
            fiscal_year="2023-24",
            total_income=1000000000.0,
            profit_after_tax=150000000.0,
            total_assets=5000000000.0,
            capital_adequacy_ratio=15.5,
            npa_ratio=2.3
        )
        db.add(financial)
        db.commit()
        print(f"✓ Added financial data")
        
        # Query with relationship
        print("\nQuerying with relationships...")
        nbfc_with_data = db.query(NBFC).filter(NBFC.id == nbfc.id).first()
        print(f"✓ NBFC has {len(nbfc_with_data.financial_data)} financial records")
        
        # DELETE
        print("\nCleaning up test data...")
        db.delete(nbfc)  # Cascade will delete related records
        db.commit()
        print("✓ Test data deleted")
        
        print("\n✅ All CRUD operations successful!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    test_crud()