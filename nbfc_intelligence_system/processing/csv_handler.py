"""
CSV/Excel file handler
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class CSVHandler:
    """Handle CSV and Excel files"""
    
    def __init__(self, file_path: str, name_column: str, url_column: Optional[str] = None):
        """
        Initialize CSV handler
        
        Args:
            file_path: Path to CSV/Excel file
            name_column: Column containing NBFC names
            url_column: Column containing URLs (optional)
        """
        self.file_path = Path(file_path)
        self.name_column = name_column
        self.url_column = url_column
        self.df = None
        
        self._load_file()
    
    def _load_file(self):
        """Load CSV or Excel file"""
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        try:
            # Detect file type
            ext = self.file_path.suffix.lower()
            
            if ext == '.csv':
                self.df = pd.read_csv(self.file_path)
                logger.info(f"✓ Loaded CSV: {self.file_path}")
            elif ext in ['.xlsx', '.xls']:
                self.df = pd.read_excel(self.file_path)
                logger.info(f"✓ Loaded Excel: {self.file_path}")
            else:
                raise ValueError(f"Unsupported file type: {ext}")
            
            # Add row index
            self.df['_row_index'] = range(1, len(self.df) + 1)
            
            # Validate columns
            if self.name_column not in self.df.columns:
                raise ValueError(f"Column '{self.name_column}' not found. Available: {self.df.columns.tolist()}")
            
            logger.info(f"  Total rows: {len(self.df)}")
            logger.info(f"  Columns: {', '.join(self.df.columns.tolist())}")
            
        except Exception as e:
            logger.error(f"Failed to load file: {e}")
            raise
    
    def get_columns(self) -> List[str]:
        """Get list of columns"""
        return self.df.columns.tolist()
    
    def get_row_count(self) -> int:
        """Get total number of rows"""
        return len(self.df)
    
    def get_nbfc_by_row(self, row_number: int) -> Dict:
        """Get NBFC data from specific row"""
        if row_number < 1 or row_number > len(self.df):
            raise ValueError(f"Row {row_number} out of range (1-{len(self.df)})")
        
        row = self.df.iloc[row_number - 1]
        
        return {
            'name': str(row[self.name_column]).strip(),
            'url': str(row[self.url_column]).strip() if self.url_column and pd.notna(row.get(self.url_column)) else None,
            'row_index': row_number,
            'source_file': self.file_path.name
        }
    
    def get_nbfc_by_rows(self, row_numbers: List[int]) -> List[Dict]:
        """Get multiple NBFCs by row numbers"""
        nbfcs = []
        for row_num in row_numbers:
            try:
                nbfc = self.get_nbfc_by_row(row_num)
                nbfcs.append(nbfc)
            except ValueError as e:
                logger.warning(f"⚠ {e}")
        return nbfcs
    
    def get_nbfc_range(self, start_row: int, end_row: int) -> List[Dict]:
        """Get NBFCs from row range"""
        start_row = max(1, start_row)
        end_row = min(len(self.df), end_row)
        
        return self.get_nbfc_by_rows(list(range(start_row, end_row + 1)))
    
    def get_all_nbfcs(self) -> List[Dict]:
        """Get all NBFCs"""
        return self.get_nbfc_range(1, len(self.df))
    
    def search_by_name(self, search_term: str) -> List[Dict]:
        """Search NBFCs by name"""
        mask = self.df[self.name_column].str.contains(search_term, case=False, na=False)
        matching_indices = self.df[mask]['_row_index'].tolist()
        return self.get_nbfc_by_rows(matching_indices)