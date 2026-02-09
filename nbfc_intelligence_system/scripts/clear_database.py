"""
Clear all NBFC data from database
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from config.database import engine

def clear_database():
    """Delete all NBFC data"""
    
    print("="*70)
    print("⚠️  WARNING: This will delete ALL NBFC data from database!")
    print("="*70)
    print("\nTables that will be cleared:")
    print("  - nbfc_contacts")
    print("  - nbfc_business_profile")
    print("  - financial_data")
    print("  - news_articles")
    print("  - compliance_records")
    print("  - scraping_logs")
    print("  - nbfcs")
    
    confirm = input("\nType 'DELETE' to confirm: ").strip()
    
    if confirm != 'DELETE':
        print("\n❌ Cancelled. (You typed: '{}')".format(confirm))
        return
    
    print("\n🗑️  Deleting data...")
    
    try:
        with engine.begin() as conn:
            # Delete in correct order (respecting foreign keys)
            tables_deleted = []
            
            try:
                result = conn.execute(text("DELETE FROM nbfc_contacts"))
                count = result.rowcount
                tables_deleted.append(f"nbfc_contacts: {count} rows")
                print(f"  ✓ Deleted {count} contacts")
            except Exception as e:
                print(f"  ⚠ nbfc_contacts: {e}")
            
            try:
                result = conn.execute(text("DELETE FROM nbfc_business_profile"))
                count = result.rowcount
                tables_deleted.append(f"nbfc_business_profile: {count} rows")
                print(f"  ✓ Deleted {count} business profiles")
            except Exception as e:
                print(f"  ⚠ nbfc_business_profile: {e}")
            
            try:
                result = conn.execute(text("DELETE FROM financial_data"))
                count = result.rowcount
                tables_deleted.append(f"financial_data: {count} rows")
                print(f"  ✓ Deleted {count} financial records")
            except Exception as e:
                print(f"  ⚠ financial_data: {e}")
            
            try:
                result = conn.execute(text("DELETE FROM news_articles"))
                count = result.rowcount
                tables_deleted.append(f"news_articles: {count} rows")
                print(f"  ✓ Deleted {count} news articles")
            except Exception as e:
                print(f"  ⚠ news_articles: {e}")
            
            try:
                result = conn.execute(text("DELETE FROM compliance_records"))
                count = result.rowcount
                tables_deleted.append(f"compliance_records: {count} rows")
                print(f"  ✓ Deleted {count} compliance records")
            except Exception as e:
                print(f"  ⚠ compliance_records: {e}")
            
            try:
                result = conn.execute(text("DELETE FROM scraping_logs"))
                count = result.rowcount
                tables_deleted.append(f"scraping_logs: {count} rows")
                print(f"  ✓ Deleted {count} scraping logs")
            except Exception as e:
                print(f"  ⚠ scraping_logs: {e}")
            
            try:
                result = conn.execute(text("DELETE FROM nbfcs"))
                count = result.rowcount
                tables_deleted.append(f"nbfcs: {count} rows")
                print(f"  ✓ Deleted {count} NBFCs")
            except Exception as e:
                print(f"  ⚠ nbfcs: {e}")
        
        print("\n" + "="*70)
        print("✅ DATABASE CLEARED SUCCESSFULLY!")
        print("="*70)
        print("\nSummary:")
        for table in tables_deleted:
            print(f"  • {table}")
        
        print("\n✅ You can now process new data.")
        
    except Exception as e:
        print(f"\n❌ Error during deletion: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    clear_database()