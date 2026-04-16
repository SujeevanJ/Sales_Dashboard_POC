# app.py
import streamlit as st
from data_loader import get_data
from components.pipeline_board import show_pipeline_board
from components.revenue_dashboard import show_revenue_dashboard
from components.account_board import show_account_board
from components.interactions_log import show_interactions_log

# Groq Integration
from groq import Groq
import os

st.set_page_config(page_title="Sales Unified View", layout="wide")
st.title("📊 Sales Data Unified View")
st.caption("Revenue & Pipeline POC | AI-Powered | Modular Architecture")

# ====================== SIDEBAR ======================
with st.sidebar:
    st.header("🔑 API Settings")
    
    groq_key = st.text_input(
        "Groq API Key",
        type="password",
        help="Get free key from: https://console.groq.com/keys"
    )
    
    if groq_key and groq_key.strip():
        st.session_state.groq_api_key = groq_key.strip()
        st.success("✅ Groq API Connected")
    elif st.session_state.get("groq_api_key"):
        st.success("✅ Groq API Connected")
    else:
        st.warning("Enter Groq API key to enable AI features")

    st.divider()
    
    st.header("Data Source")
    use_real = st.toggle(
        "🟢 Use Real-Time Data (HubSpot + Gmail)", 
        value=True,
        help="Toggle between synthetic data and real CRM + Email data"
    )

    st.header("Filters")
    stage_filter = st.multiselect(
        "Deal Stage", 
        ["Prospecting", "Qualification", "Proposal", "Negotiation", "Closed-Won", "Closed-Lost"],
        default=["Prospecting", "Qualification", "Proposal"]
    )

# ====================== LOAD DATA ======================
deals_df, accounts_df, interactions_df, revenue_ts = get_data(use_real=use_real)

# Apply stage filter
if stage_filter:
    filtered_deals = deals_df[deals_df["Stage"].isin(stage_filter)].copy()
else:
    filtered_deals = deals_df.copy()

# ====================== KPI ROW ======================
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_pipeline = filtered_deals["Value"].sum() if not filtered_deals.empty else 0
    st.metric("Total Pipeline", f"${total_pipeline:,.0f}")

with col2:
    win_rate = "68%"  # You can make this dynamic later
    st.metric("Win Rate", win_rate)

with col3:
    st.metric("Active Deals", len(filtered_deals))

with col4:
    avg_engagement = filtered_deals["Engagement_Score"].mean() if not filtered_deals.empty else 0
    st.metric("Avg Engagement", f"{avg_engagement:.0f}%")

st.divider()

# ====================== TABS ======================
tab1, tab2, tab3, tab4 = st.tabs(["Pipeline Board", "Revenue Dashboard", "Account Board", "Interactions"])

with tab1:
    show_pipeline_board(filtered_deals)
    
    # ====================== AI Deal Analysis ======================
    st.subheader("🔍 AI Deal Analysis")
    if not filtered_deals.empty:
        selected_deal_id = st.selectbox("Select a Deal for AI Analysis", 
                                       options=filtered_deals["Deal_ID"].unique(),
                                       key="deal_selector")
        
        selected_deal = filtered_deals[filtered_deals["Deal_ID"] == selected_deal_id].iloc[0].to_dict()
        
        if st.button("🚀 Get AI Recommendation", type="primary"):
            if not st.session_state.get("groq_api_key"):
                st.error("❌ Please enter your Groq API key in the sidebar.")
            else:
                with st.spinner("Groq is analyzing the deal..."):
                    try:
                        client = Groq(api_key=st.session_state.groq_api_key)
                        
                        prompt = f"""
You are an expert sales strategist. Analyze this deal and give actionable recommendations:

Deal Name: {selected_deal.get('Deal_Name')}
Account: {selected_deal.get('Account')}
Stage: {selected_deal.get('Stage')}
Value: ${selected_deal.get('Value')}
Health: {selected_deal.get('Health')}
Engagement Score: {selected_deal.get('Engagement_Score')}%
Risk Alerts: {selected_deal.get('Risk_Alerts', 'None')}

Provide:
1. Current situation summary
2. Key risks
3. Recommended next actions (be specific)
4. Suggested messaging for the next touchpoint
"""

                        response = client.chat.completions.create(
                            model="llama-3.3-70b-versatile",
                            messages=[{"role": "user", "content": prompt}],
                            temperature=0.7,
                            max_tokens=800
                        )
                        
                        suggestion = response.choices[0].message.content
                        st.markdown("### AI Recommendation")
                        st.markdown(suggestion)
                        
                    except Exception as e:
                        st.error(f"Groq API Error: {e}")
    else:
        st.info("No deals match the selected filters.")

with tab2:
    show_revenue_dashboard(revenue_ts)

with tab3:
    show_account_board(accounts_df)   # passing both if your component supports

with tab4:
    show_interactions_log(interactions_df)

# ====================== REFRESH BUTTON ======================
if use_real:
    if st.button("🔄 Refresh Real Data Now"):
        st.rerun()

st.caption("✅ Sales Unified Dashboard | Powered by HubSpot + Gmail + Groq")