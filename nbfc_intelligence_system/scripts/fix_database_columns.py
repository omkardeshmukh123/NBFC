"""
Fix database column sizes to accommodate longer text
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text
from config.database import engine

def fix_columns():
    """Increase VARCHAR limits for text fields"""
    
    print("="*70)
    print("FIXING DATABASE COLUMN SIZES")
    print("="*70)
    
    sql_commands = [
        # Fix customer_segment (currently 100, needs 500)
        "ALTER TABLE nbfc_business_profile ALTER COLUMN customer_segment TYPE VARCHAR(500);",
        
        # Fix geographic_focus (currently 100, needs 300)
        "ALTER TABLE nbfc_business_profile ALTER COLUMN geographic_focus TYPE VARCHAR(300);",
        
        # Fix typical_loan_size (currently 50, needs 200)
        "ALTER TABLE nbfc_business_profile ALTER COLUMN typical_loan_size TYPE VARCHAR(200);",
        
        # Fix interest_rate_range (currently 50, needs 200)
        "ALTER TABLE nbfc_business_profile ALTER COLUMN interest_rate_range TYPE VARCHAR(200);",
        
        # Fix parent_company (currently 255, should be fine but let's be safe)
        "ALTER TABLE nbfc_business_profile ALTER COLUMN parent_company TYPE VARCHAR(500);",
    ]
    
    try:
        with engine.begin() as conn:
            for sql in sql_commands:
                print(f"\nExecuting: {sql[:80]}...")
                conn.execute(text(sql))
                print("  ✓ Done")
        
        print("\n" + "="*70)
        print("✅ ALL COLUMNS FIXED SUCCESSFULLY!")
        print("="*70)
        print("\nYou can now re-run the processing.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_columns()