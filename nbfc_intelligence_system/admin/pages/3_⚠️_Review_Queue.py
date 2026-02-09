"""
Review queue page for low-confidence items
"""

import streamlit as st
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from admin.utils.database import get_review_queue, get_nbfc_detail
import pandas as pd

st.set_page_config(page_title="Review Queue", page_icon="⚠️", layout="wide")

st.title("⚠️ Review Queue")
st.markdown("Items that need human review and validation")
st.markdown("---")

# Initialize session state
if 'review_nbfc_id' not in st.session_state:
    st.session_state.review_nbfc_id = None

# Header stats
col1, col2 = st.columns([1, 4])

with col1:
    if st.button("🔄 Refresh Queue"):
        st.rerun()

st.markdown("---")

try:
    # Get review queue
    queue = get_review_queue(limit=100)
    
    if not queue:
        st.success("🎉 No items in review queue! Everything looks good.")
        st.balloons()
    else:
        st.warning(f"⚠️ {len(queue)} items need review")
        
        # Summary stats
        stat_col1, stat_col2, stat_col3 = st.columns(3)
        
        low_conf = sum(1 for item in queue if item['confidence'] == 'low')
        medium_conf = sum(1 for item in queue if item['confidence'] == 'medium')
        
        with stat_col1:
            st.metric("Total Items", len(queue))
        
        with stat_col2:
            st.metric("Low Confidence", low_conf, delta=None, delta_color="inverse")
        
        with stat_col3:
            st.metric("Medium Confidence", medium_conf)
        
        st.markdown("---")
        
        # Display queue
        st.markdown("### 📋 Items Needing Review")
        
        for item in queue:
            with st.container():
                # Create expandable section for each item
                col_a, col_b, col_c, col_d, col_e = st.columns([3, 2, 2, 1, 1])
                
                with col_a:
                    st.markdown(f"**{item['name']}**")
                
                with col_b:
                    focus_display = item['focus'] or 'Not classified'
                    st.text(f"🎯 {focus_display}")
                
                with col_c:
                    conf_emoji = {
                        'low': '🔴',
                        'medium': '🟡',
                        'high': '🟢'
                    }.get(item['confidence'], '⚪')
                    st.text(f"{conf_emoji} {item['confidence'].upper()}")
                
                with col_d:
                    completeness_pct = item['completeness'] * 100
                    st.text(f"{completeness_pct:.0f}%")
                
                with col_e:
                    if st.button("Review", key=f"review_{item['id']}"):
                        st.session_state.review_nbfc_id = item['id']
                        st.rerun()
                
                # Show why it needs review
                reasons = []
                if item['confidence'] == 'low':
                    reasons.append("Low confidence score")
                if item['completeness'] < 0.7:
                    reasons.append(f"Only {item['completeness']*100:.0f}% complete")
                if not item['focus'] or item['focus'] == 'Other':
                    reasons.append("Unclear lending focus")
                
                if reasons:
                    st.caption(f"⚠️ Reasons: {', '.join(reasons)}")
                
                st.divider()
        
        # Bulk actions
        st.markdown("---")
        st.markdown("### 🔧 Bulk Actions")
        
        action_col1, action_col2 = st.columns(2)
        
        with action_col1:
            st.info("💡 **Coming Soon:** Bulk approve, bulk reject, assign to team members")
        
        with action_col2:
            csv = pd.DataFrame(queue).to_csv(index=False)
            st.download_button(
                label="📥 Export Review Queue",
                data=csv,
                file_name="review_queue.csv",
                mime="text/csv"
            )

except Exception as e:
    st.error(f"❌ Error loading review queue: {e}")

# Detail review panel
if st.session_state.review_nbfc_id:
    try:
        detail = get_nbfc_detail(st.session_state.review_nbfc_id)
        
        if detail:
            st.markdown("---")
            st.markdown("## 🔍 Detailed Review")
            
            # Back button
            if st.button("⬅️ Back to Queue"):
                st.session_state.review_nbfc_id = None
                st.rerun()
            
            st.markdown("---")
            
            nbfc = detail['nbfc']
            profile = detail['profile']
            
            # Review form
            st.markdown(f"### Reviewing: {nbfc.name}")
            
            if profile:
                review_col1, review_col2 = st.columns(2)
                
                with review_col1:
                    st.markdown("#### 📊 Current Data")
                    
                    st.markdown(f"**Business Summary:**")
                    st.info(profile.business_summary or "Not available")
                    
                    st.markdown(f"**Primary Focus:** {profile.primary_focus or 'Not set'}")
                    st.markdown(f"**Customer Segment:** {profile.customer_segment or 'Not set'}")
                    st.markdown(f"**Geographic Focus:** {profile.geographic_focus or 'Not set'}")
                    
                    if profile.loan_types:
                        st.markdown("**Loan Types:**")
                        for lt in profile.loan_types:
                            st.markdown(f"- {lt}")
                    
                    st.markdown(f"**Fit Score:** {profile.partnership_fit_score or 0}/10")
                    st.markdown(f"**Confidence:** {profile.confidence_level or 'N/A'}")
                    st.markdown(f"**Completeness:** {float(profile.data_completeness or 0)*100:.0f}%")
                
                with review_col2:
                    st.markdown("#### ✏️ Review Actions")
                    
                    st.warning("⚠️ Review interface coming soon!")
                    
                    st.markdown("**Planned Actions:**")
                    st.markdown("- ✅ Approve data")
                    st.markdown("- ✏️ Edit incorrect fields")
                    st.markdown("- 🔄 Re-process with improved prompt")
                    st.markdown("- 🗑️ Mark as invalid")
                    st.markdown("- 👤 Assign to team member")
                    st.markdown("- 💬 Add review notes")
                    
                    st.markdown("---")
                    
                    # Placeholder action buttons
                    action_button_col1, action_button_col2 = st.columns(2)
                    
                    with action_button_col1:
                        if st.button("✅ Approve", use_container_width=True):
                            st.success("✅ Approved! (Feature coming soon)")
                    
                    with action_button_col2:
                        if st.button("🗑️ Reject", use_container_width=True):
                            st.error("🗑️ Rejected! (Feature coming soon)")
                
                # Source data
                st.markdown("---")
                st.markdown("#### 📄 Source Information")
                
                if profile.source_urls:
                    st.markdown("**Scraped Pages:**")
                    for url in profile.source_urls:
                        st.markdown(f"- [{url}]({url})")
                
                if profile.llm_model:
                    st.caption(f"Model: {profile.llm_model} | Prompt: v{profile.prompt_version or '1.0'}")
                
                if profile.extraction_date:
                    st.caption(f"Extracted: {profile.extraction_date.strftime('%Y-%m-%d %H:%M')}")
                
                # Contacts
                st.markdown("---")
                contacts = detail['contacts']
                if contacts:
                    st.markdown("#### 📞 Contact Information")
                    for contact in contacts:
                        st.markdown(f"**{contact.person_name}** - {contact.designation}")
                        st.markdown(f"- Email: {contact.email or 'Not available'}")
                        st.markdown(f"- LinkedIn: {contact.linkedin_url or 'Not available'}")
                        st.markdown(f"- Confidence: {float(contact.confidence_score or 0):.0%}")
                else:
                    st.warning("No contacts found")
            
            else:
                st.error("No profile data available for this NBFC")
    
    except Exception as e:
        st.error(f"❌ Error loading review details: {e}")
        if st.button("⬅️ Back to Queue"):
            st.session_state.review_nbfc_id = None
            st.rerun()

# Help section
st.markdown("---")
with st.expander("ℹ️ How to use the Review Queue"):
    st.markdown("""
    ### Review Queue Guide
    
    **What is the Review Queue?**
    - NBFCs with low confidence scores
    - Incomplete data extractions
    - Unclear classifications
    
    **Why do items need review?**
    - Low confidence (< 70%)
    - Missing key information
    - Ambiguous lending focus
    - No contact information found
    
    **What to do:**
    1. Click "Review" on any item
    2. Check the extracted data
    3. Verify against source website
    4. Approve, edit, or reject
    
    **Best Practices:**
    - Review high-value NBFCs first
    - Check multiple sources when unsure
    - Add notes for team members
    - Re-process if extraction was clearly wrong
    """)