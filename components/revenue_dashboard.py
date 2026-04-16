# components/revenue_dashboard.py
import streamlit as st
import plotly.express as px

def show_revenue_dashboard(revenue_ts):
    st.subheader("📈 Revenue Dashboard")
    
    if revenue_ts.empty:
        st.warning("No revenue data available.")
        return

    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            revenue_ts, 
            x="Week", 
            y=["Captured_Revenue", "Target_Revenue"],
            title="Revenue Captured vs Target",
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.line(
            revenue_ts, 
            x="Week", 
            y="Captured_Revenue", 
            title="Cumulative Revenue Trend",
            markers=True
        )
        st.plotly_chart(fig2, use_container_width=True)