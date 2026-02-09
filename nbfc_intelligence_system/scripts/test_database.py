"""
Test database with sample CRUD operations
"""

import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from datetime import datetime
from config.database import SessionLocal
from models import NBFC, FinancialData, NewsArticle, ComplianceRecord, ScrapingLog


def insert_sample_data():
    """Insert sample NBFC data"""
    db = SessionLocal()
    
    try:
        print("📝 Inserting sample NBFC data...")
        
        # Create sample NBFC
        nbfc = NBFC(
            name="Bajaj Finance Limited",
            registration_number="N-13.00548",
            category="Asset Finance Company",
            rbi_registration_date=datetime(1998, 3, 30),
            city="Pune",
            state="Maharashtra",
            contact_email="investor@bajajfinserv.in",
            website="https://www.bajajfinserv.in",
            assets_under_management=250000000000.0,  # 250 billion
            net_worth=45000000000.0,  # 45 billion
            credit_rating="AAA",
            is_active=True,
            status="Active"
        )
        db.add(nbfc)
        db.commit()
        db.refresh(nbfc)
        print(f"✓ Created NBFC: {nbfc.name} (ID: {nbfc.id})")
        
        # Add financial data
        financial = FinancialData(
            nbfc_id=nbfc.id,
            fiscal_year="2023-24",
            quarter="Q4",
            reporting_date=datetime(2024, 3, 31),
            total_income=35000000000.0,
            profit_after_tax=12000000000.0,
            total_assets=250000000000.0,
            net_worth=45000000000.0,
            capital_adequacy_ratio=22.5,
            npa_ratio=0.95,
            return_on_assets=4.8,
            return_on_equity=26.7,
            source="Company Annual Report"
        )
        db.add(financial)
        db.commit()
        print(f"✓ Added financial data for FY {financial.fiscal_year}")
        
        # Add sample news article
        article = NewsArticle(
            nbfc_id=nbfc.id,
            title="Bajaj Finance reports strong Q4 results",
            content="Bajaj Finance Limited reported robust earnings...",
            source="Economic Times",
            url="https://example.com/bajaj-finance-q4-results",
            published_date=datetime(2024, 4, 15),
            sentiment_score=0.75,
            sentiment_label="positive",
            category="Financial"
        )
        db.add(article)
        db.commit()
        print(f"✓ Added news article: {article.title}")
        
        # Add scraping log
        log = ScrapingLog(
            source="RBI Website",
            url="https://www.rbi.org.in",
            status="Success",
            records_scraped=1,
            started_at=datetime.now(),
            completed_at=datetime.now()
        )
        db.add(log)
        db.commit()
        print(f"✓ Added scraping log")
        
        print(f"\n✅ Sample data inserted successfully!")
        
        # Query and display
        print(f"\n📊 Current database status:")
        print(f"   NBFCs: {db.query(NBFC).count()}")
        print(f"   Financial Records: {db.query(FinancialData).count()}")
        print(f"   News Articles: {db.query(NewsArticle).count()}")
        print(f"   Compliance Records: {db.query(ComplianceRecord).count()}")
        print(f"   Scraping Logs: {db.query(ScrapingLog).count()}")
        
        # Test relationship query
        print(f"\n🔗 Testing relationships:")
        nbfc_with_data = db.query(NBFC).filter(NBFC.id == nbfc.id).first()
        print(f"   {nbfc_with_data.name}:")
        print(f"      - Financial records: {len(nbfc_with_data.financial_data)}")
        print(f"      - News articles: {len(nbfc_with_data.news_articles)}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 70)
    print("TESTING DATABASE WITH SAMPLE DATA")
    print("=" * 70)
    insert_sample_data()