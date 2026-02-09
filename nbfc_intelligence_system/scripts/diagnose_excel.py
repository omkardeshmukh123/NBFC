"""
Diagnose Excel file to understand the structure
"""

import pandas as pd
import os

# Try multiple possible locations
possible_paths = [
    "data/input/NBFCsandARCs10012023__6_.xlsx",
    "data/input/NBFCsandARCs10012023 (6).XLSX",
    "NBFCsandARCs10012023__6_.xlsx",
    "NBFCsandARCs10012023 (6).XLSX"
]

file_path = None
for path in possible_paths:
    if os.path.exists(path):
        file_path = path
        break

if not file_path:
    print("❌ Excel file not found!")
    print("\nSearching in current directory and data/input/...")
    
    # List files in data/input
    if os.path.exists("data/input"):
        print("\nFiles in data/input/:")
        for f in os.listdir("data/input"):
            print(f"  - {f}")
    
    # Ask user for path
    file_path = input("\nEnter full path to Excel file: ").strip()

if not os.path.exists(file_path):
    print(f"❌ File not found: {file_path}")
    exit(1)

print("="*70)
print("EXCEL FILE DIAGNOSTIC")
print("="*70)
print(f"Reading: {file_path}")

# Read Excel
df = pd.read_excel(file_path)

print(f"\nTotal rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")

print("\n" + "="*70)
print("FIRST 15 ROWS - ALL COLUMNS:")
print("="*70)
print(df.head(15))

print("\n" + "="*70)
print("ROWS 8-30 FROM COLUMN 2 (NBFC Names):")
print("="*70)
for i in range(7, min(30, len(df))):
    val = df.iloc[i, 1]
    val_str = str(val).strip()
    starts_with_digit = val_str[0].isdigit() if val_str else False
    print(f"Row {i+1}: '{val}' | Starts with digit: {starts_with_digit}")

print("\n" + "="*70)
print("SUMMARY:")
print("="*70)

# Count names starting with digits (from row 8 onwards)
names = df.iloc[7:, 1].astype(str).str.strip()
names = names[names != 'nan']
names = names[names != '']

digit_starts = names[names.str[0].str.isdigit()]
letter_starts = names[~names.str[0].str.isdigit()]

print(f"Total valid names (from row 8): {len(names)}")
print(f"Starting with digit: {len(digit_starts)}")
print(f"Starting with letter: {len(letter_starts)}")

if len(digit_starts) > 0:
    print(f"\nSample digit-starting names:")
    for name in digit_starts.head(10):
        print(f"  - {name}")
