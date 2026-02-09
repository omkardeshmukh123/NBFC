"""
Database setup script
Creates PostgreSQL database and initializes schema
"""

import sys
import psycopg2
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_database():
    """Create PostgreSQL database if it doesn't exist"""
    logger.info("Creating PostgreSQL database...")
    
    try:
        # Connect to postgres database first
        conn = psycopg2.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database='postgres'
        )
        conn.autocommit = True
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute(f"SELECT 1 FROM pg_database WHERE datname='{settings.DB_NAME}'")
        exists = cur.fetchone()
        
        if not exists:
            cur.execute(f"CREATE DATABASE {settings.DB_NAME}")
            logger.info(f"✓ Database '{settings.DB_NAME}' created")
        else:
            logger.info(f"✓ Database '{settings.DB_NAME}' already exists")
        
        cur.close()
        conn.close()
        return True
        
    except psycopg2.Error as e:
        logger.error(f"✗ Database creation failed: {e}")
        return False

def create_tables():
    """Create all tables using SQLAlchemy"""
    logger.info("Creating database tables...")
    
    try:
        import config.database
        Base = config.database.Base
        engine = config.database.engine
        
        # Import all models (ADD NBFCContact)
        import models.nbfc_models
        
        Base.metadata.create_all(bind=engine)
        
        logger.info("✓ All tables created successfully")
        return True
        
    except Exception as e:
        logger.error(f"✗ Table creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def verify_tables():
    """Verify all tables were created"""
    logger.info("Verifying tables...")
    
    try:
        conn = psycopg2.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            database=settings.DB_NAME,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD
        )
        
        cur = conn.cursor()
        
        # List all tables
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        
        tables = cur.fetchall()
        
        expected_tables = [
            'nbfcs',
            'financial_data',
            'news_articles',
            'compliance_records',
            'scraping_logs',
            'nbfc_business_profile'
        ]
        
        print("\n  Tables found:")
        table_names = [t[0] for t in tables]
        
        for expected in expected_tables:
            if expected in table_names:
                print(f"    ✓ {expected}")
            else:
                print(f"    ✗ {expected} (missing)")
        
        # Show any extra tables
        extra = set(table_names) - set(expected_tables)
        if extra:
            print(f"\n  Additional tables:")
            for table in extra:
                print(f"    • {table}")
        
        cur.close()
        conn.close()
        
        return len(table_names) >= 6
        
    except Exception as e:
        logger.error(f"✗ Table verification failed: {e}")
        return False

def test_connection():
    """Test database connection"""
    logger.info("Testing database connection...")
    
    try:
        from config.database import test_connection as test_conn
        return test_conn()
    except Exception as e:
        logger.error(f"✗ Connection test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("="*70)
    print("NBFC INTELLIGENCE SYSTEM - DATABASE SETUP")
    print("="*70)
    
    print("\nThis script will:")
    print("1. Create PostgreSQL database")
    print("2. Create all tables")
    print("3. Verify table creation")
    print("4. Test connection")
    
    print(f"\nTarget database: {settings.DB_NAME}")
    print(f"Host: {settings.DB_HOST}:{settings.DB_PORT}")
    print(f"User: {settings.DB_USER}")
    
    confirm = input("\nContinue? (y/n): ").lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    print("\n" + "-"*70)
    print("Step 1: Creating database")
    print("-"*70)
    
    if not create_database():
        print("\n✗ Database creation failed!")
        return
    
    print("\n" + "-"*70)
    print("Step 2: Creating tables")
    print("-"*70)
    
    if not create_tables():
        print("\n✗ Table creation failed!")
        print("\nTroubleshooting:")
        print("  1. Check if PostgreSQL is running")
        print("  2. Verify .env credentials are correct")
        print("  3. Ensure user has CREATE TABLE permission")
        return
    
    print("\n" + "-"*70)
    print("Step 3: Verifying tables")
    print("-"*70)
    
    if not verify_tables():
        print("\n⚠ Some tables may be missing")
    
    print("\n" + "-"*70)
    print("Step 4: Testing connection")
    print("-"*70)
    
    if test_connection():
        print("\n" + "="*70)
        print("✓ DATABASE SETUP COMPLETE!")
        print("="*70)
        print(f"\nDatabase: {settings.DB_NAME}")
        print(f"Tables: 6 created (nbfcs, financial_data, news_articles,")
        print(f"        compliance_records, scraping_logs, nbfc_business_profile)")
        
        print("\nNext steps:")
        print("  1. Test Ollama: python scripts/test_ollama.py")
        print("  2. Test extraction: python scripts/test_business_profile.py")
        print("  3. Test pipeline: python scripts/quick_test.py")
        print("  4. Start processing: python cli/interactive_menu.py")
    else:
        print("\n✗ Connection test failed!")

if __name__ == "__main__":
    main()