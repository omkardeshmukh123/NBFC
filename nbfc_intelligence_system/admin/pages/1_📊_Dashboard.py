"""
Dashboard page with statistics and visualizations
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from admin.utils.database import get_stats, get_focus_distribution
from admin.components.charts import (
    confidence_pie_chart,
    focus_bar_chart,
    progress_gauge,
    contact_extraction_chart
)

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

st.title("📊 Dashboard")
st.markdown("Real-time overview of NBFC processing and analysis")
st.markdown("---")

# Refresh button
col1, col2, col3 = st.columns([1, 1, 4])
with col1:
    if st.button("🔄 Refresh Data"):
        st.rerun()

try:
    # Get data
    stats = get_stats()
    focus_dist = get_focus_distribution()
    
    # Key metrics row
    st.markdown("### 📈 Key Performance Indicators")
    
    metric_col1, metric_col2, metric_col3, metric_col4, metric_col5 = st.columns(5)
    
    with metric_col1:
        st.metric(
            label="Total NBFCs",
            value=stats['total_nbfcs'],
            delta=None
        )
    
    with metric_col2:
        processed_pct = (stats['processed'] / stats['total_nbfcs'] * 100) if stats['total_nbfcs'] > 0 else 0
        st.metric(
            label="Processed",
            value=stats['processed'],
            delta=f"{processed_pct:.1f}%"
        )
    
    with metric_col3:
        confidence_pct = (stats['high_confidence'] / stats['processed'] * 100) if stats['processed'] > 0 else 0
        st.metric(
            label="High Confidence",
            value=stats['high_confidence'],
            delta=f"{confidence_pct:.1f}%",
            delta_color="normal" if confidence_pct > 70 else "inverse"
        )
    
    with metric_col4:
        contact_pct = (stats['with_contacts'] / stats['processed'] * 100) if stats['processed'] > 0 else 0
        st.metric(
            label="With Contacts",
            value=stats['with_contacts'],
            delta=f"{contact_pct:.1f}%"
        )
    
    with metric_col5:
        st.metric(
            label="Need Review",
            value=stats['need_review'],
            delta=None,
            delta_color="inverse"
        )
    
    st.markdown("---")
    
    # Charts row 1
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.markdown("### 📊 Processing Progress")
        if stats['total_nbfcs'] > 0:
            progress_fig = progress_gauge(stats['processed'], stats['total_nbfcs'])
            st.plotly_chart(progress_fig, use_container_width=True)
        else:
            st.info("No NBFCs in database yet")
    
    with chart_col2:
        st.markdown("### 🎯 Confidence Distribution")
        if stats['processed'] > 0:
            confidence_fig = confidence_pie_chart(stats)
            st.plotly_chart(confidence_fig, use_container_width=True)
        else:
            st.info("No processed NBFCs yet")
    
    st.markdown("---")
    
    # Charts row 2
    chart_col3, chart_col4 = st.columns(2)
    
    with chart_col3:
        st.markdown("### 📞 Contact Extraction Rate")
        if stats['processed'] > 0:
            contact_fig = contact_extraction_chart(stats['with_contacts'], stats['processed'])
            st.plotly_chart(contact_fig, use_container_width=True)
            
            # Additional contact stats
            st.markdown("**Contact Statistics:**")
            st.write(f"- Total Contacts Found: {stats['with_contacts']}")
            st.write(f"- NBFCs Without Contacts: {stats['processed'] - stats['with_contacts']}")
            st.write(f"- Extraction Success Rate: {contact_pct:.1f}%")
        else:
            st.info("No processed NBFCs yet")
    
    with chart_col4:
        st.markdown("### 🎯 NBFCs by Lending Focus")
        if focus_dist:
            focus_fig = focus_bar_chart(focus_dist)
            st.plotly_chart(focus_fig, use_container_width=True)
            
            # Top focus areas
            st.markdown("**Top Focus Areas:**")
            sorted_focus = sorted(focus_dist.items(), key=lambda x: x[1], reverse=True)
            for focus, count in sorted_focus[:5]:
                st.write(f"- {focus}: {count} NBFCs")
        else:
            st.info("No focus distribution data yet")
    
    st.markdown("---")
    
    # Data quality section
    st.markdown("### 🔍 Data Quality Overview")
    
    quality_col1, quality_col2, quality_col3 = st.columns(3)
    
    with quality_col1:
        st.markdown("#### ✅ High Quality")
        if stats['processed'] > 0:
            high_quality_pct = (stats['high_confidence'] / stats['processed'] * 100)
            st.progress(high_quality_pct / 100)
            st.write(f"{high_quality_pct:.1f}% of processed NBFCs")
        else:
            st.write("No data yet")
    
    with quality_col2:
        st.markdown("#### ⚠️ Needs Review")
        if stats['processed'] > 0:
            review_pct = (stats['need_review'] / stats['processed'] * 100)
            st.progress(review_pct / 100)
            st.write(f"{review_pct:.1f}% need human review")
        else:
            st.write("No data yet")
    
    with quality_col3:
        st.markdown("#### 📊 Profile Completion")
        if stats['processed'] > 0:
            profile_pct = (stats['with_profiles'] / stats['processed'] * 100)
            st.progress(profile_pct / 100)
            st.write(f"{profile_pct:.1f}% have complete profiles")
        else:
            st.write("No data yet")
    
    st.markdown("---")
    
    # System health indicators
    st.markdown("### 💚 System Health")
    
    health_col1, health_col2, health_col3, health_col4 = st.columns(4)
    
    with health_col1:
        st.success("✅ Database: Operational")
    
    with health_col2:
        if stats['processed'] > 0:
            st.success("✅ Processing: Active")
        else:
            st.info("ℹ️ Processing: Ready")
    
    with health_col3:
        if stats['high_confidence'] > stats['need_review']:
            st.success("✅ Quality: Good")
        else:
            st.warning("⚠️ Quality: Needs Attention")
    
    with health_col4:
        if contact_pct > 30:
            st.success("✅ Contact Extraction: Good")
        else:
            st.warning("⚠️ Contact Extraction: Low")
    
    # Recommendations
    st.markdown("---")
    st.markdown("### 💡 Recommendations")
    
    recommendations = []
    
    if stats['need_review'] > 10:
        recommendations.append(f"⚠️ You have {stats['need_review']} items in the review queue. Consider reviewing them.")
    
    if stats['processed'] < stats['total_nbfcs'] * 0.5:
        recommendations.append(f"📊 Only {processed_pct:.0f}% NBFCs processed. Continue processing to get more insights.")
    
    if contact_pct < 30 and stats['processed'] > 10:
        recommendations.append(f"📞 Contact extraction rate is {contact_pct:.1f}%. Consider improving the extraction prompt.")
    
    if not recommendations:
        st.success("✅ Everything looks good! Keep up the great work.")
    else:
        for rec in recommendations:
            st.warning(rec)
    
except Exception as e:
    st.error(f"❌ Error loading dashboard: {e}")
    st.info("💡 Make sure the database is running and properly configured.")

# Footer
st.markdown("---")
st.caption("Dashboard updates automatically when you refresh. Last updated: just now")