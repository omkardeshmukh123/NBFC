"""
Interactive command-line interface for NBFC processing
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional
import time

from processing.csv_handler import CSVHandler
from processing.pipeline import pipeline
from database.operations import NBFCOperations
from config.settings import settings
from config.database import test_connection

logger = logging.getLogger(__name__)

class InteractiveCLI:
    """Interactive menu for NBFC processing"""
    
    def __init__(self):
        self.handler: Optional[CSVHandler] = None
        self.db = NBFCOperations()
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def print_header(self):
        """Print application header"""
        print("\n" + "="*70)
        print("NBFC INTELLIGENCE SYSTEM")
        print("Automated Data Extraction from NBFC Websites")
        print("="*70 + "\n")
    
    def setup_file_handler(self) -> bool:
        """Setup CSV/Excel file handler"""
        self.clear_screen()
        self.print_header()
        print("STEP 1: File Configuration")
        print("-" * 70)
        
        # Get file path
        while True:
            print(f"\nInput directory: {settings.INPUT_DIR}")
            file_path = input("Enter CSV/Excel filename (or full path): ").strip()
            
            # Check if full path or just filename
            if not os.path.isabs(file_path):
                file_path = settings.INPUT_DIR / file_path
            else:
                file_path = Path(file_path)
            
            if file_path.exists():
                break
            else:
                print(f"✗ File not found: {file_path}")
                retry = input("Try again? (y/n): ").lower()
                if retry != 'y':
                    return False
        
        # Load file to show columns
        import pandas as pd
        try:
            ext = file_path.suffix.lower()
            if ext == '.csv':
                df = pd.read_csv(file_path)
            elif ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                print(f"✗ Unsupported file type: {ext}")
                return False
            
            columns = df.columns.tolist()
            
            print(f"\n✓ File loaded: {file_path.name}")
            print(f"  Rows: {len(df)}")
            print(f"\nAvailable columns:")
            for i, col in enumerate(columns, 1):
                print(f"  {i}. {col}")
            
            # Get name column
            print(f"\nWhich column contains NBFC names?")
            while True:
                name_input = input("Enter column number or name: ").strip()
                
                try:
                    # Try as number
                    col_num = int(name_input)
                    if 1 <= col_num <= len(columns):
                        name_column = columns[col_num - 1]
                        break
                except ValueError:
                    # Try as name
                    if name_input in columns:
                        name_column = name_input
                        break
                
                print(f"✗ Invalid. Enter 1-{len(columns)} or exact column name.")
            
            # Get URL column (optional)
            print(f"\nWhich column contains URLs? (optional)")
            print("Press Enter to skip (system will search for websites)")
            url_input = input("Enter column number or name: ").strip()
            
            url_column = None
            if url_input:
                try:
                    col_num = int(url_input)
                    if 1 <= col_num <= len(columns):
                        url_column = columns[col_num - 1]
                except ValueError:
                    if url_input in columns:
                        url_column = url_input
            
            # Create handler
            self.handler = CSVHandler(str(file_path), name_column, url_column)
            
            print(f"\n✓ Configuration complete!")
            print(f"  Name column: {name_column}")
            print(f"  URL column: {url_column if url_column else 'Not provided (will search)'}")
            
            input("\nPress Enter to continue...")
            return True
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            input("Press Enter to continue...")
            return False
    
    def display_main_menu(self) -> str:
        """Display main menu"""
        self.clear_screen()
        self.print_header()
        
        # File info
        if self.handler:
            print(f"File: {self.handler.file_path.name}")
            print(f"Total NBFCs: {self.handler.get_row_count()}")
            print(f"Name column: {self.handler.name_column}")
            print(f"URL column: {self.handler.url_column if self.handler.url_column else 'Not provided'}")
        
        # Database stats
        stats = self.db.get_statistics()
        if stats['total'] > 0:
            print(f"\nDatabase: {stats['total']} processed | {stats['needs_review']} need review | {stats['avg_confidence']:.0%} avg confidence")
        
        print("\n" + "-"*70)
        print("PROCESSING OPTIONS:")
        print("-"*70)
        print("\n1. Process single NBFC (by row number)")
        print("2. Process multiple NBFCs (specific rows)")
        print("3. Process row range (e.g., rows 1-10)")
        print("4. Process ALL NBFCs in file")
        print("5. Search and process by name")
        
        print("\n" + "-"*70)
        print("VIEW OPTIONS:")
        print("-"*70)
        print("\n6. Preview file data")
        print("7. View processed NBFCs")
        print("8. View review queue")
        print("9. Export results to CSV")
        
        print("\n0. Exit")
        
        return input("\nSelect option (0-9): ").strip()
    
    def process_single(self):
        """Process single NBFC"""
        self.clear_screen()
        print("="*70)
        print("PROCESS SINGLE NBFC")
        print("="*70)
        
        # Show preview
        print(f"\nTotal rows: 1-{self.handler.get_row_count()}")
        
        try:
            row_num = int(input(f"\nEnter row number: "))
            nbfc_data = self.handler.get_nbfc_by_row(row_num)
            
            print(f"\nWill process: {nbfc_data['name']}")
            if nbfc_data['url']:
                print(f"URL: {nbfc_data['url']}")
            else:
                print("URL: Will search automatically")
            
            confirm = input("\nContinue? (y/n): ").lower()
            if confirm != 'y':
                return
            
            # Process
            success = pipeline.process_nbfc(nbfc_data)
            
            if success:
                print(f"\n✓ Successfully processed!")
            else:
                print(f"\n✗ Processing failed")
            
            input("\nPress Enter to continue...")
            
        except ValueError:
            print("\n✗ Invalid row number")
            input("Press Enter to continue...")
        except Exception as e:
            print(f"\n✗ Error: {e}")
            input("Press Enter to continue...")
    
    def process_multiple(self):
        """Process multiple specific NBFCs"""
        self.clear_screen()
        print("="*70)
        print("PROCESS MULTIPLE NBFCs")
        print("="*70)
        
        print(f"\nTotal rows: 1-{self.handler.get_row_count()}")
        print("\nEnter row numbers separated by commas")
        print("Example: 1,3,5,10")
        
        row_input = input("\nRow numbers: ").strip()
        
        try:
            row_numbers = [int(x.strip()) for x in row_input.split(',')]
            nbfcs = self.handler.get_nbfc_by_rows(row_numbers)
            
            print(f"\nWill process {len(nbfcs)} NBFCs:")
            for nbfc in nbfcs[:5]:  # Show first 5
                print(f"  - Row {nbfc['row_index']}: {nbfc['name']}")
            if len(nbfcs) > 5:
                print(f"  ... and {len(nbfcs) - 5} more")
            
            confirm = input("\nContinue? (y/n): ").lower()
            if confirm != 'y':
                return
            
            # Process
            successful = 0
            failed = 0
            
            for i, nbfc_data in enumerate(nbfcs, 1):
                print(f"\n[{i}/{len(nbfcs)}] Processing...")
                
                if pipeline.process_nbfc(nbfc_data):
                    successful += 1
                else:
                    failed += 1
                
                # Wait between requests
                if i < len(nbfcs):
                    print(f"\n⏳ Waiting {settings.WAIT_BETWEEN_REQUESTS} seconds...")
                    time.sleep(settings.WAIT_BETWEEN_REQUESTS)
            
            print(f"\n{'='*70}")
            print(f"COMPLETE: {successful} successful, {failed} failed")
            print(f"{'='*70}")
            
            input("\nPress Enter to continue...")
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            input("Press Enter to continue...")
    
    def process_range(self):
        """Process row range"""
        self.clear_screen()
        print("="*70)
        print("PROCESS ROW RANGE")
        print("="*70)
        
        print(f"\nTotal rows: 1-{self.handler.get_row_count()}")
        
        try:
            start_row = int(input("\nStart row: "))
            end_row = int(input("End row: "))
            
            nbfcs = self.handler.get_nbfc_range(start_row, end_row)
            
            print(f"\nWill process {len(nbfcs)} NBFCs (rows {start_row}-{end_row})")
            print(f"Estimated time: {len(nbfcs) * 1.5:.0f} minutes")
            
            confirm = input("\nContinue? (y/n): ").lower()
            if confirm != 'y':
                return
            
            # Process
            successful = 0
            failed = 0
            start_time = time.time()
            
            for i, nbfc_data in enumerate(nbfcs, 1):
                print(f"\n[{i}/{len(nbfcs)}] Row {nbfc_data['row_index']}: {nbfc_data['name']}")
                
                if pipeline.process_nbfc(nbfc_data):
                    successful += 1
                else:
                    failed += 1
                
                # Progress update every 10
                if i % 10 == 0:
                    elapsed = (time.time() - start_time) / 60
                    remaining = ((time.time() - start_time) / i) * (len(nbfcs) - i) / 60
                    print(f"\n{'─'*70}")
                    print(f"Progress: {i}/{len(nbfcs)} ({i/len(nbfcs)*100:.0f}%)")
                    print(f"Success: {successful} | Failed: {failed}")
                    print(f"Time: {elapsed:.1f}m elapsed, ~{remaining:.1f}m remaining")
                    print(f"{'─'*70}")
                
                # Wait between requests
                if i < len(nbfcs):
                    time.sleep(settings.WAIT_BETWEEN_REQUESTS)
            
            total_time = (time.time() - start_time) / 60
            
            print(f"\n{'='*70}")
            print(f"COMPLETE")
            print(f"{'='*70}")
            print(f"Successful: {successful}")
            print(f"Failed: {failed}")
            print(f"Total time: {total_time:.1f} minutes")
            print(f"{'='*70}")
            
            input("\nPress Enter to continue...")
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            input("Press Enter to continue...")
    
    def process_all(self):
        """Process all NBFCs"""
        self.clear_screen()
        print("="*70)
        print("PROCESS ALL NBFCs")
        print("="*70)
        
        total = self.handler.get_row_count()
        
        print(f"\n⚠️  WARNING: This will process ALL {total} NBFCs")
        print(f"Estimated time: {total * 1.5 / 60:.1f} hours")
        print(f"This is a long-running operation!")
        
        confirm = input("\nType 'YES' to confirm: ")
        if confirm != "YES":
            print("✗ Cancelled")
            input("Press Enter to continue...")
            return
        
        nbfcs = self.handler.get_all_nbfcs()
        
        # Process
        successful = 0
        failed = 0
        start_time = time.time()
        
        for i, nbfc_data in enumerate(nbfcs, 1):
            print(f"\n[{i}/{total}] Row {nbfc_data['row_index']}: {nbfc_data['name']}")
            
            if pipeline.process_nbfc(nbfc_data):
                successful += 1
            else:
                failed += 1
            
            # Progress update
            if i % 10 == 0:
                elapsed = (time.time() - start_time) / 60
                remaining = ((time.time() - start_time) / i) * (total - i) / 60
                print(f"\n{'─'*70}")
                print(f"Progress: {i}/{total} ({i/total*100:.0f}%)")
                print(f"Success: {successful} | Failed: {failed}")
                print(f"Time: {elapsed:.1f}m elapsed, ~{remaining:.1f}m remaining")
                print(f"{'─'*70}")
            
            # Wait
            if i < total:
                time.sleep(settings.WAIT_BETWEEN_REQUESTS)
        
        total_time = (time.time() - start_time) / 60
        
        print(f"\n{'='*70}")
        print(f"COMPLETE")
        print(f"{'='*70}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Total time: {total_time:.1f} minutes ({total_time/60:.1f} hours)")
        print(f"{'='*70}")
        
        input("\nPress Enter to continue...")
    
    def preview_file(self):
        """Preview file data"""
        self.clear_screen()
        print("="*70)
        print("FILE PREVIEW")
        print("="*70)
        
        print(f"\nFile: {self.handler.file_path.name}")
        print(f"Total rows: {self.handler.get_row_count()}\n")
        
        # Show first 10 rows
        for i in range(1, min(11, self.handler.get_row_count() + 1)):
            nbfc = self.handler.get_nbfc_by_row(i)
            url_info = f" | {nbfc['url']}" if nbfc['url'] else " | (no URL)"
            print(f"{i:3d}. {nbfc['name']}{url_info}")
        
        if self.handler.get_row_count() > 10:
            print(f"\n... and {self.handler.get_row_count() - 10} more rows")
        
        input("\nPress Enter to continue...")
    
    def view_processed(self):
        """View processed NBFCs"""
        self.clear_screen()
        print("="*70)
        print("PROCESSED NBFCs")
        print("="*70)
        
        nbfcs = self.db.get_all_nbfcs(limit=20)
        
        if not nbfcs:
            print("\nNo NBFCs processed yet.")
            input("\nPress Enter to continue...")
            return
        
        print(f"\nShowing latest {len(nbfcs)} NBFCs:\n")
        
        for nbfc in nbfcs:
            status_icon = "✓" if nbfc.confidence_score >= 0.7 else "⚠"
            print(f"{status_icon} {nbfc.nbfc_name}")
            print(f"   Confidence: {nbfc.confidence_score:.0%} | Status: {nbfc.processing_status}")
            if nbfc.lending_focus:
                import json
                focus = json.loads(nbfc.lending_focus) if isinstance(nbfc.lending_focus, str) else nbfc.lending_focus
                if isinstance(focus, list) and len(focus) > 0:
                    categories = [item.get('category', '') for item in focus if isinstance(item, dict)]
                    print(f"   Focus: {', '.join(categories)}")
            print()
        
        input("Press Enter to continue...")
    
    def view_review_queue(self):
        """View review queue"""
        self.clear_screen()
        print("="*70)
        print("REVIEW QUEUE")
        print("="*70)
        
        queue = self.db.get_review_queue()
        
        if not queue:
            print("\n✓ No NBFCs need review!")
            input("\nPress Enter to continue...")
            return
        
        print(f"\n⚠️  {len(queue)} NBFCs need manual review:\n")
        
        for nbfc in queue:
            print(f"• {nbfc.nbfc_name}")
            print(f"  Confidence: {nbfc.confidence_score:.0%}")
            print(f"  URL: {nbfc.website_url}")
            print()
        
        input("Press Enter to continue...")
    
    def export_results(self):
        """Export results to CSV"""
        self.clear_screen()
        print("="*70)
        print("EXPORT RESULTS")
        print("="*70)
        
        import pandas as pd
        from datetime import datetime
        
        nbfcs = self.db.get_all_nbfcs()
        
        if not nbfcs:
            print("\nNo data to export.")
            input("\nPress Enter to continue...")
            return
        
        # Convert to DataFrame
        data = []
        for nbfc in nbfcs:
            import json
            
            # Extract lending focus categories
            focus = nbfc.lending_focus
            if isinstance(focus, str):
                focus = json.loads(focus)
            focus_categories = ', '.join([item.get('category', '') for item in focus if isinstance(item, dict)]) if focus else ''
            
            # Extract product count
            products = nbfc.products
            if isinstance(products, str):
                products = json.loads(products)
            product_count = len(products) if products else 0
            
            data.append({
                'NBFC Name': nbfc.nbfc_name,
                'Website': nbfc.website_url,
                'Description': nbfc.description,
                'Lending Focus': focus_categories,
                'Products Count': product_count,
                'Confidence': nbfc.confidence_score,
                'Status': nbfc.processing_status,
                'Needs Review': nbfc.needs_review,
                'Processed Date': nbfc.created_at
            })
        
        df = pd.DataFrame(data)
        
        # Export
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = settings.OUTPUT_DIR / f'nbfc_results_{timestamp}.csv'
        
        df.to_csv(output_file, index=False)
        
        print(f"\n✓ Exported {len(nbfcs)} NBFCs to:")
        print(f"  {output_file}")
        
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main run loop"""
        # Test connections first
        self.clear_screen()
        self.print_header()
        
        print("Checking system status...")
        print("-" * 70)
        
        # Test database
        print("\n1. Testing database connection...")
        if not test_connection():
            print("\n✗ Database connection failed!")
            print("Please check your PostgreSQL configuration in .env")
            input("\nPress Enter to exit...")
            return
        
        # Test Ollama
        print("\n2. Testing Ollama connection...")
        from extraction.ollama_client import ollama_client
        if not ollama_client.test_connection():
            print("\n✗ Ollama connection failed!")
            print("Please ensure Ollama is running: ollama serve")
            input("\nPress Enter to exit...")
            return
        
        print("\n✓ All systems ready!")
        input("\nPress Enter to continue...")
        
        # Setup file handler
        if not self.setup_file_handler():
            return
        
        # Main menu loop
        while True:
            choice = self.display_main_menu()
            
            if choice == '1':
                self.process_single()
            elif choice == '2':
                self.process_multiple()
            elif choice == '3':
                self.process_range()
            elif choice == '4':
                self.process_all()
            elif choice == '5':
                print("\n(Search feature - implement if needed)")
                input("Press Enter to continue...")
            elif choice == '6':
                self.preview_file()
            elif choice == '7':
                self.view_processed()
            elif choice == '8':
                self.view_review_queue()
            elif choice == '9':
                self.export_results()
            elif choice == '0':
                print("\nGoodbye!")
                break
            else:
                input("\n✗ Invalid option. Press Enter to continue...")


def main():
    """Entry point"""
    # Setup logging
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(settings.LOG_FILE),
            logging.StreamHandler()
        ]
    )
    
    # Run CLI
    cli = InteractiveCLI()
    cli.run()


if __name__ == "__main__":
    main()