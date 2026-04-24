# components/revenue_dashboard.py
import streamlit as st
import plotly.express as px
from style_utils import apply_custom_chart_theme

def show_revenue_dashboard(revenue_ts):
    st.markdown("### 📈 Revenue Performance")
    
    if revenue_ts.empty:
        st.warning("No revenue data available.")
        return

    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            revenue_ts, 
            x="Week", 
            y=["Captured_Revenue", "Target_Revenue"],
            title="Revenue vs Target",
            barmode='group',
            template="plotly_white"
        )
        fig = apply_custom_chart_theme(fig)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.line(
            revenue_ts, 
            x="Week", 
            y="Captured_Revenue", 
            title="Revenue Velocity",
            markers=True,
            template="plotly_white"
        )
        fig2 = apply_custom_chart_theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)