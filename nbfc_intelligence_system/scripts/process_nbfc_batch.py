"""
Process NBFCs in batches with progress tracking
"""

import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from processing.pipeline import pipeline
import time
from datetime import datetime

def process_batch(csv_file, start_row, end_row):
    """Process a batch of NBFCs"""
    
    print("="*70)
    print(f"PROCESSING NBFCs - Rows {start_row} to {end_row}")
    print("="*70)
    
    # Read CSV
    df = pd.read_csv(csv_file)
    total_nbfcs = len(df)
    
    print(f"\nTotal NBFCs in file: {total_nbfcs}")
    print(f"Processing batch: {start_row} to {end_row}")
    
    # Validate range
    if end_row > total_nbfcs:
        end_row = total_nbfcs
        print(f"Adjusted end_row to {end_row} (max available)")
    
    batch_df = df.iloc[start_row-1:end_row]  # -1 because CSV is 0-indexed
    
    print(f"\nBatch size: {len(batch_df)} NBFCs")
    print("\nFirst 5 in batch:")
    print(batch_df.head())
    
    confirm = input(f"\nProcess these {len(batch_df)} NBFCs? (y/n): ").lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    
    print("\n" + "="*70)
    print("STARTING PROCESSING")
    print("="*70)
    
    start_time = time.time()
    success_count = 0
    fail_count = 0
    
    results = []
    
    for idx, row in batch_df.iterrows():
        actual_row = idx + 1
        
        print(f"\n{'='*70}")
        print(f"Processing {actual_row}/{total_nbfcs}: {row['name']}")
        print(f"Progress: {idx - (start_row-1) + 1}/{len(batch_df)} in this batch")
        print(f"{'='*70}")
        
        nbfc_data = {
            'name': row['name'],
            'url': row.get('website', None),  # Will be None, pipeline will search
            'row_index': actual_row,
            'source_file': csv_file
        }
        
        try:
            success = pipeline.process_nbfc(nbfc_data)
            
            if success:
                success_count += 1
                status = "✅ SUCCESS"
            else:
                fail_count += 1
                status = "❌ FAILED"
            
            results.append({
                'row': actual_row,
                'name': row['name'],
                'status': status
            })
            
        except Exception as e:
            fail_count += 1
            results.append({
                'row': actual_row,
                'name': row['name'],
                'status': f"❌ ERROR: {str(e)}"
            })
    
    # Summary
    elapsed = time.time() - start_time
    
    print("\n" + "="*70)
    print("BATCH PROCESSING COMPLETE")
    print("="*70)
    print(f"\nTotal processed: {len(batch_df)}")
    print(f"✅ Success: {success_count}")
    print(f"❌ Failed: {fail_count}")
    print(f"⏱️  Time: {elapsed/60:.1f} minutes ({elapsed/len(batch_df):.1f}s per NBFC)")
    
    # Success rate
    success_rate = (success_count / len(batch_df) * 100) if len(batch_df) > 0 else 0
    print(f"📊 Success Rate: {success_rate:.1f}%")
    
    # Save results
    results_df = pd.DataFrame(results)
    results_file = f"data/output/batch_{start_row}_{end_row}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    results_df.to_csv(results_file, index=False)
    print(f"\n📄 Results saved to: {results_file}")
    
    # Show failed ones
    if fail_count > 0:
        print("\n⚠️  Failed NBFCs:")
        for r in results:
            if "❌" in r['status']:
                print(f"  Row {r['row']}: {r['name']}")

if __name__ == "__main__":
    import sys
    
    csv_file = "data/input/nbfc_list.csv"
    
    print("="*70)
    print("NBFC BATCH PROCESSOR")
    print("="*70)
    print(f"\nCSV File: {csv_file}")
    
    # Read total count
    df = pd.read_csv(csv_file)
    total = len(df)
    print(f"Total NBFCs available: {total}")
    
    print("\n" + "="*70)
    print("BATCH OPTIONS:")
    print("="*70)
    print("1. Test batch (rows 1-10)")
    print("2. Small batch (rows 1-100)")
    print("3. Custom range")
    print("4. Full dataset")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == "1":
        start_row = 1
        end_row = 10
    elif choice == "2":
        start_row = 1
        end_row = 100
    elif choice == "3":
        start_row = int(input("Start row: "))
        end_row = int(input("End row: "))
    elif choice == "4":
        start_row = 1
        end_row = total
    else:
        print("Invalid choice")
        sys.exit(1)
    
    process_batch(csv_file, start_row, end_row)