# components/account_board.py
import streamlit as st
import plotly.express as px

def show_account_board(accounts_df):
    st.subheader("🏢 Account Board")

    if accounts_df.empty:
        st.warning("No account data available from the selected source.")
        return

    # Summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Accounts", len(accounts_df))
    with col2:
        st.metric("Total ARR", f"${accounts_df['ARR'].sum():,}")
    with col3:
        good_health = len(accounts_df[accounts_df['Health'].str.contains("🟢")])
        st.metric("Healthy Accounts", good_health)

    # Main table
    st.dataframe(
        accounts_df.sort_values("ARR", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "ARR": st.column_config.NumberColumn("ARR", format="$%d"),
            "Engagement_Score": st.column_config.ProgressColumn("Engagement", min_value=0, max_value=100),
        }
    )

    # Optional: Health distribution chart
    st.subheader("Account Health Distribution")
    health_counts = accounts_df['Health'].value_counts()
    fig = px.pie(names=health_counts.index, values=health_counts.values, title="Health Breakdown")
    st.plotly_chart(fig, use_container_width=True)