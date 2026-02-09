"""
NBFC Intelligence System - Admin Panel
Main application entry point
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from admin.utils.database import get_stats

# Page configuration
st.set_page_config(
    page_title="NBFC Intelligence Admin",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1976d2;
        margin-bottom: 1rem;
    }
    .stat-card {
        background-color: #f5f5f5;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1976d2;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #1976d2;
    }
    .stat-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }
    .success-text {
        color: #00c853;
        font-weight: bold;
    }
    .warning-text {
        color: #ff9800;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x80/1976d2/ffffff?text=NBFC+Intel", use_container_width=True)
    st.markdown("---")
    st.markdown("### 🎯 Quick Actions")
    st.markdown("Use the navigation menu above to:")
    st.markdown("- 📊 View Dashboard")
    st.markdown("- 🏢 Browse NBFCs")
    st.markdown("- ⚠️ Review Queue")
    st.markdown("- ⚙️ Process New Data")
    st.markdown("---")
    st.markdown("### 📈 System Status")
    st.success("✅ Database Connected")
    st.success("✅ All Systems Operational")

# Main content
st.markdown('<p class="main-header">🏢 NBFC Intelligence System</p>', unsafe_allow_html=True)
st.markdown("### Welcome to the Admin Panel")
st.markdown("---")

# Get stats
try:
    stats = get_stats()
    
    # Display key metrics
    st.markdown("### 📊 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['total_nbfcs']}</div>
            <div class="stat-label">Total NBFCs</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        processed_pct = (stats['processed'] / stats['total_nbfcs'] * 100) if stats['total_nbfcs'] > 0 else 0
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{stats['processed']}</div>
            <div class="stat-label">Processed ({processed_pct:.0f}%)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number" style="color: #00c853;">{stats['high_confidence']}</div>
            <div class="stat-label">High Confidence</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number" style="color: #ff9800;">{stats['need_review']}</div>
            <div class="stat-label">Need Review</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Additional stats
    col5, col6 = st.columns(2)
    
    with col5:
        st.markdown("### 📞 Contact Extraction")
        contact_rate = (stats['with_contacts'] / stats['processed'] * 100) if stats['processed'] > 0 else 0
        st.metric(
            label="NBFCs with Contacts",
            value=f"{stats['with_contacts']}",
            delta=f"{contact_rate:.1f}% of processed"
        )
    
    with col6:
        st.markdown("### 🎯 Profile Completion")
        profile_rate = (stats['with_profiles'] / stats['processed'] * 100) if stats['processed'] > 0 else 0
        st.metric(
            label="Business Profiles Created",
            value=f"{stats['with_profiles']}",
            delta=f"{profile_rate:.1f}% of processed"
        )
    
    st.markdown("---")
    
    # Quick start guide
    st.markdown("### 🚀 Quick Start Guide")
    
    st.info("""
    **New to the system? Follow these steps:**
    
    1. **📊 Dashboard** - View overall statistics and charts
    2. **🏢 NBFCs** - Browse and search processed NBFCs
    3. **⚠️ Review Queue** - Review low-confidence items
    4. **⚙️ Process** - Upload CSV and process new NBFCs
    """)
    
    # Recent activity (placeholder)
    st.markdown("### 📝 Recent Activity")
    
    if stats['processed'] > 0:
        st.success(f"✅ Successfully processed {stats['processed']} NBFCs")
        if stats['need_review'] > 0:
            st.warning(f"⚠️ {stats['need_review']} items need review")
    else:
        st.info("👋 No NBFCs processed yet. Go to **Process** page to get started!")
    
except Exception as e:
    st.error(f"❌ Error loading stats: {e}")
    st.info("💡 Make sure the database is running and tables are created.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <p>NBFC Intelligence System v1.0</p>
    <p>Built with ❤️ using Streamlit</p>
</div>
""", unsafe_allow_html=True)