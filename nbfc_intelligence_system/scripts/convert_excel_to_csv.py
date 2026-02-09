"""
Convert Excel to CSV for processing
"""

import pandas as pd
import os

def convert_excel_to_csv(excel_file, output_csv):
    """Convert Excel to CSV with name column only"""
    
    print(f"Reading Excel file: {excel_file}")
    
    if not os.path.exists(excel_file):
        print(f"❌ File not found: {excel_file}")
        return False
    
    try:
        # Read Excel file
        df = pd.read_excel(excel_file)
        
        print(f"✓ Found {len(df)} total rows")
        print(f"✓ Found {len(df.columns)} columns")
        
        print("\nFirst 10 rows to verify:")
        for i in range(10):
            print(f"  Row {i+1}: Column 2 = '{df.iloc[i, 1]}'")
        
        # Extract Column 2 (NBFC names) - index 1
        # START FROM ROW 2 (index 1), NOT ROW 8!
        # Row 1 is the header "SR No."
        nbfc_names = df.iloc[1:, 1]  # Skip only first row (header)
        
        # Convert to dataframe
        output_df = pd.DataFrame({'name': nbfc_names})
        
        # Clean data
        output_df['name'] = output_df['name'].astype(str).str.strip()
        output_df = output_df[output_df['name'] != 'nan']
        output_df = output_df[output_df['name'] != '']
        output_df = output_df[output_df['name'].str.len() > 2]
        
        # Reset index
        output_df = output_df.reset_index(drop=True)
        
        print(f"\n✓ Extracted {len(output_df)} valid NBFCs")
        print("\nFirst 20 NBFCs:")
        for i in range(min(20, len(output_df))):
            name = output_df.iloc[i]['name']
            starts_with = "🔢 DIGIT" if name[0].isdigit() else "🔤 LETTER"
            print(f"  {i+1:3d}. {starts_with} - {name}")
        
        # Count digit-starting names
        digit_count = sum(1 for name in output_df['name'] if name[0].isdigit())
        print(f"\n📊 Statistics:")
        print(f"  Total NBFCs: {len(output_df)}")
        print(f"  Starting with digit: {digit_count}")
        print(f"  Starting with letter: {len(output_df) - digit_count}")
        
        # Save to CSV
        output_df.to_csv(output_csv, index=False)
        print(f"\n✅ SUCCESS! Saved to: {output_csv}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*70)
    print("EXCEL TO CSV CONVERTER")
    print("="*70)
    
    # Correct file path
    input_file = r"C:\Users\admin\Downloads\NBFC\nbfc_intelligence_system\data\NBFCsandARCs10012023 (6).XLSX"
    output_file = "data/input/nbfc_list.csv"
    
    print(f"\nInput:  {input_file}")
    print(f"Output: {output_file}")
    
    confirm = input("\nProceed? (y/n): ").lower()
    if confirm == 'y':
        convert_excel_to_csv(input_file, output_file)