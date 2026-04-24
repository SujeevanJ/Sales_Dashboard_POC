# components/account_board.py
import streamlit as st
import plotly.express as px
from style_utils import create_kpi_card, apply_custom_chart_theme

def show_account_board(accounts_df, interactions_df=None):
    st.markdown("### 🏢 Strategic Account Board")

    if accounts_df.empty:
        st.warning("No account data available from the selected source.")
        return

    # Summary metrics using custom cards
    col1, col2, col3 = st.columns(3)
    with col1:
        create_kpi_card("Total Accounts", len(accounts_df), icon="🏢", color="#4F46E5")
    with col2:
        create_kpi_card("Total ARR", f"${accounts_df['ARR'].sum():,}", icon="💰", color="#10B981")
    with col3:
        # Check if Health column exists and handle potential issues
        if 'Health' in accounts_df.columns:
            good_health = len(accounts_df[accounts_df['Health'].str.contains("🟢", na=False)])
        else:
            good_health = 0
        create_kpi_card("Healthy Accounts", good_health, icon="🌱", color="#8B5CF6")

    st.markdown("<br>", unsafe_allow_html=True)

    # Detailed Account View Section
    st.markdown("#### 🔍 Account Intelligence")
    acc_select_col, acc_action_col = st.columns([1, 1])
    
    with acc_select_col:
        selected_acc = st.selectbox("Select Account for Details", options=accounts_df["Account"].unique(), key="acc_detail_selector")
    
    if selected_acc:
        acc_data = accounts_df[accounts_df["Account"] == selected_acc].iloc[0]
        
        with st.container():
            st.markdown(f"""
            <div style="background: white; padding: 20px; border-radius: 12px; border: 1px solid #E2E8F0; margin-bottom: 20px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h2 style="margin: 0; color: #1E293B;">{selected_acc}</h2>
                    <span style="background: #EEF2FF; color: #4F46E5; padding: 4px 12px; border-radius: 20px; font-weight: 600; font-size: 0.8rem;">{acc_data.get('Industry', 'Industry N/A')}</span>
                </div>
                <hr style="margin: 15px 0; border: 0; border-top: 1px solid #F1F5F9;">
                <div style="display: flex; gap: 40px;">
                    <div>
                        <div style="color: #64748B; font-size: 0.8rem; text-transform: uppercase; margin-bottom: 4px;">Annual Revenue (ARR)</div>
                        <div style="font-size: 1.25rem; font-weight: 700;">${acc_data.get('ARR', 0):,}</div>
                    </div>
                    <div>
                        <div style="color: #64748B; font-size: 0.8rem; text-transform: uppercase; margin-bottom: 4px;">Health Status</div>
                        <div style="font-size: 1.25rem; font-weight: 700;">{acc_data.get('Health', 'N/A')}</div>
                    </div>
                    <div>
                        <div style="color: #64748B; font-size: 0.8rem; text-transform: uppercase; margin-bottom: 4px;">Engagement Score</div>
                        <div style="font-size: 1.25rem; font-weight: 700; color: #4F46E5;">{acc_data.get('Engagement_Score', 0)}%</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Show Recent Interactions for this account
            if interactions_df is not None and not interactions_df.empty:
                acc_interactions = interactions_df[interactions_df["Account"] == selected_acc].sort_values("Date", ascending=False).head(5)
                
                if not acc_interactions.empty:
                    st.markdown("##### 🕒 Recent Interactions")
                    for _, row in acc_interactions.iterrows():
                        icon = "📧" if row['Type'] == "Email" else "📞" if row['Type'] == "Call" else "🤝"
                        with st.expander(f"{icon} {row['Date']} - {row['Type']}: {row['Summary'][:50]}...", expanded=False):
                            st.write(f"**Date:** {row['Date']}")
                            st.write(f"**Type:** {row['Type']}")
                            st.write(f"**Summary:** {row['Summary']}")
                            if 'Contact' in row and row['Contact']:
                                st.write(f"**Contact:** {row['Contact']}")
                                if "@" in str(row['Contact']):
                                    st.markdown(f"[✉️ Send Email](mailto:{row['Contact']})", unsafe_allow_html=True)
                else:
                    st.info(f"No recent interactions found for {selected_acc}.")

    st.divider()

    # Main table
    st.markdown("#### 📋 Account Inventory")
    st.dataframe(
        accounts_df.sort_values("ARR", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "ARR": st.column_config.NumberColumn("ARR", format="$%d"),
            "Engagement_Score": st.column_config.ProgressColumn("Engagement", min_value=0, max_value=100),
        }
    )

    # Health distribution chart
    st.markdown("#### 📊 Portfolio Health")
    health_counts = accounts_df['Health'].value_counts()
    fig = px.pie(names=health_counts.index, values=health_counts.values, hole=0.4, template="plotly_white")
    fig = apply_custom_chart_theme(fig)
    st.plotly_chart(fig, use_container_width=True)