"""
NBFCs list page with search and filter
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from admin.utils.database import get_nbfc_list, get_nbfc_detail
import pandas as pd

st.set_page_config(page_title="NBFCs", page_icon="🏢", layout="wide")

st.title("🏢 NBFCs Database")
st.markdown("Browse, search, and view detailed information about NBFCs")
st.markdown("---")

# Search and filter section
col1, col2, col3 = st.columns([3, 2, 1])

with col1:
    search = st.text_input("🔍 Search by name", placeholder="Enter NBFC name...")

with col2:
    focus_filter = st.selectbox(
        "Filter by Focus",
        ["All", "MSME", "Rural", "Consumer", "Housing", "EV", "Gold Loans", "Other"]
    )

with col3:
    if st.button("🔄 Refresh"):
        st.rerun()

st.markdown("---")

# Check if user wants to view details
if 'view_nbfc_id' in st.query_params:
    nbfc_id = int(st.query_params['view_nbfc_id'])
    
    try:
        detail = get_nbfc_detail(nbfc_id)
        
        if detail:
            # Back button
            if st.button("⬅️ Back to List"):
                del st.query_params['view_nbfc_id']
                st.rerun()
            
            st.markdown("---")
            
            # NBFC Basic Info
            nbfc = detail['nbfc']
            st.markdown(f"## 📄 {nbfc.name}")
            
            info_col1, info_col2 = st.columns(2)
            
            with info_col1:
                st.markdown("### Basic Information")
                if nbfc.website:
                    st.markdown(f"🌐 **Website:** [{nbfc.website}]({nbfc.website})")
                if nbfc.city:
                    st.markdown(f"📍 **Location:** {nbfc.city}, {nbfc.state or 'N/A'}")
                if nbfc.category:
                    st.markdown(f"🏷️ **Category:** {nbfc.category}")
                if nbfc.last_scraped_at:
                    st.markdown(f"🕒 **Last Scraped:** {nbfc.last_scraped_at.strftime('%Y-%m-%d %H:%M')}")
            
            with info_col2:
                st.markdown("### Status")
                if nbfc.is_active:
                    st.success("✅ Active")
                else:
                    st.error("❌ Inactive")
                if nbfc.status:
                    st.info(f"Status: {nbfc.status}")
            
            st.markdown("---")
            
            # Business Profile
            profile = detail['profile']
            if profile:
                st.markdown("## 📊 Business Profile")
                
                profile_col1, profile_col2 = st.columns(2)
                
                with profile_col1:
                    st.markdown("### Business Intelligence")
                    if profile.business_summary:
                        st.info(profile.business_summary)
                    
                    if profile.primary_focus:
                        st.markdown(f"**Primary Focus:** {profile.primary_focus}")
                    if profile.secondary_focus:
                        st.markdown(f"**Secondary Focus:** {profile.secondary_focus}")
                    if profile.customer_segment:
                        st.markdown(f"**Customer Segment:** {profile.customer_segment}")
                    if profile.geographic_focus:
                        st.markdown(f"**Geographic Focus:** {profile.geographic_focus}")
                
                with profile_col2:
                    st.markdown("### Products & Services")
                    
                    if profile.loan_types:
                        st.markdown("**Loan Types:**")
                        for loan_type in profile.loan_types:
                            st.markdown(f"- {loan_type}")
                    
                    if profile.typical_loan_size:
                        st.markdown(f"**Typical Loan Size:** {profile.typical_loan_size}")
                    
                    if profile.interest_rate_range:
                        st.markdown(f"**Interest Rate Range:** {profile.interest_rate_range}")
                
                st.markdown("---")
                
                # Partnership Scoring
                st.markdown("## ⭐ Partnership Scoring")
                
                score_col1, score_col2, score_col3 = st.columns(3)
                
                with score_col1:
                    score = profile.partnership_fit_score or 0
                    st.metric("Fit Score", f"{score}/10")
                    st.progress(score / 10)
                
                with score_col2:
                    confidence_color = {
                        'high': '🟢',
                        'medium': '🟡',
                        'low': '🔴'
                    }.get(profile.confidence_level, '⚪')
                    st.metric("Confidence", f"{confidence_color} {profile.confidence_level or 'N/A'}")
                
                with score_col3:
                    completeness = float(profile.data_completeness or 0) * 100
                    st.metric("Data Completeness", f"{completeness:.0f}%")
                
                if profile.partnership_reasoning:
                    st.markdown("**Why this score?**")
                    st.success(profile.partnership_reasoning)
                
                if profile.risk_flags:
                    st.markdown("**⚠️ Risk Flags:**")
                    for flag in profile.risk_flags:
                        st.warning(f"- {flag}")
            
            else:
                st.warning("No business profile available for this NBFC")
            
            st.markdown("---")
            
            # Contacts
            contacts = detail['contacts']
            if contacts:
                st.markdown("## 📞 Contact Persons")
                
                for contact in contacts:
                    with st.expander(f"👤 {contact.person_name} - {contact.designation}"):
                        contact_col1, contact_col2 = st.columns(2)
                        
                        with contact_col1:
                            if contact.email:
                                st.markdown(f"📧 **Email:** {contact.email}")
                            else:
                                st.markdown("📧 **Email:** Not available")
                            
                            if contact.phone:
                                st.markdown(f"📱 **Phone:** {contact.phone}")
                        
                        with contact_col2:
                            if contact.linkedin_url:
                                st.markdown(f"🔗 **LinkedIn:** [{contact.linkedin_url}]({contact.linkedin_url})")
                            else:
                                st.markdown("🔗 **LinkedIn:** Not available")
                            
                            if contact.department:
                                st.markdown(f"🏢 **Department:** {contact.department}")
                        
                        st.markdown(f"📍 **Source:** {contact.source_url or 'Unknown'}")
                        if contact.confidence_score:
                            st.markdown(f"📊 **Confidence:** {float(contact.confidence_score):.0%}")
            else:
                st.info("📞 No contact persons found for this NBFC")
    
    except Exception as e:
        st.error(f"❌ Error loading NBFC details: {e}")
        if st.button("⬅️ Back to List"):
            del st.query_params['view_nbfc_id']
            st.rerun()

else:
    # Show list
    try:
        nbfcs = get_nbfc_list(
            search=search if search else None,
            focus=focus_filter,
            limit=50
        )
        
        if not nbfcs:
            st.warning("No NBFCs found matching your criteria.")
            st.info("💡 Try adjusting your search or filters")
        else:
            st.success(f"Found {len(nbfcs)} NBFCs")
            
            # Display as cards
            for nbfc in nbfcs:
                with st.container():
                    col_a, col_b, col_c, col_d, col_e = st.columns([3, 2, 1, 1, 1])
                    
                    with col_a:
                        st.markdown(f"**{nbfc['name']}**")
                        if nbfc['website'] and nbfc['website'] != 'None':
                            st.caption(f"🌐 {nbfc['website']}")
                    
                    with col_b:
                        st.text(f"🎯 {nbfc['focus']}")
                    
                    with col_c:
                        st.text(f"⭐ {nbfc['fit_score']}")
                    
                    with col_d:
                        confidence_emoji = {
                            'high': '🟢',
                            'medium': '🟡',
                            'low': '🔴',
                            'N/A': '⚪'
                        }.get(nbfc['confidence'], '⚪')
                        st.text(f"{confidence_emoji} {nbfc['confidence']}")
                    
                    with col_e:
                        # Use query params for navigation
                        if st.button("View", key=f"view_{nbfc['id']}"):
                            st.query_params['view_nbfc_id'] = nbfc['id']
                            st.rerun()
                    
                    st.divider()
            
            # Export button
            st.markdown("---")
            df = pd.DataFrame(nbfcs)
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Export to CSV",
                data=csv,
                file_name="nbfc_list.csv",
                mime="text/csv"
            )

    except Exception as e:
        st.error(f"❌ Error loading NBFCs: {e}")