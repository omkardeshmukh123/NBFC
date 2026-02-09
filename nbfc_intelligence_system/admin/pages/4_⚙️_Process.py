"""
Processing page - Upload CSV and process NBFCs
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

st.set_page_config(page_title="Process NBFCs", page_icon="⚙️", layout="wide")

st.title("⚙️ Process NBFCs")
st.markdown("Upload CSV file and process NBFCs through the pipeline")
st.markdown("---")

# Upload section
st.markdown("### 📤 Upload CSV File")

st.info("""
**CSV Format Required:**
- Option 1: `name,website` (faster)
- Option 2: `name` only (will auto-search)

**Example:**
```
name,website
Bajaj Finance,https://www.bajajfinserv.in
Muthoot Finance,https://www.muthootfinance.com
```
""")

uploaded_file = st.file_uploader("Choose CSV file", type=['csv'])

if uploaded_file:
    try:
        # Read CSV
        df = pd.read_csv(uploaded_file)
        
        st.success(f"✅ File uploaded successfully! Found {len(df)} NBFCs")
        
        # Preview data
        with st.expander("📋 Preview Data"):
            st.dataframe(df.head(10))
            st.caption(f"Showing first 10 of {len(df)} rows")
        
        st.markdown("---")
        
        # Processing options
        st.markdown("### ⚙️ Processing Options")
        
        st.warning("⚠️ Processing interface coming soon!")
        st.info("""
        For now, use the CLI to process NBFCs:
```bash
        python cli/interactive_menu.py
```
        
        The admin panel will be updated soon to support:
        - ▶️ Start/pause/stop processing
        - 📊 Real-time progress tracking
        - 📝 Live logs
        - 📥 Export results
        """)
        
    except Exception as e:
        st.error(f"❌ Error reading CSV: {e}")
        st.info("Make sure your CSV has 'name' column (and optionally 'website' column)")

else:
    st.info("👆 Upload a CSV file to get started")
    
    st.markdown("---")
    st.markdown("### 💡 For Now: Use CLI")
    
    st.code("""
# Process NBFCs using CLI
python cli/interactive_menu.py

# Follow the prompts to:
# 1. Select your CSV file
# 2. Choose processing option
# 3. Monitor progress
    """, language="bash")

st.markdown("---")
st.caption("💡 The CLI processing tool is fully functional. Admin panel processing coming soon!")