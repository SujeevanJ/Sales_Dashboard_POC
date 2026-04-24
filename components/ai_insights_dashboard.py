# components/ai_insights_dashboard.py
import streamlit as st
import os
from dotenv import load_dotenv
load_dotenv()

import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pandas as pd
from agents.sales_analyst_agent import SalesAnalystAgent
from style_utils import create_kpi_card, apply_custom_chart_theme


def show_ai_insights_dashboard(deals_df, accounts_df, interactions_df):
    """
    Display AI-powered insights and recommendations
    """
    st.subheader("AI Sales Intelligence")
    
    # Initialize AI agent with environment API key
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            st.error("GROQ_API_KEY not found in environment.")
            return
        ai_agent = SalesAnalystAgent(api_key)
    except Exception as e:
        st.error(f"Error initializing AI agent: {str(e)}")
        return

    
    # Create tabs for different AI features
    tab1, tab2, tab3, tab4 = st.tabs(["Pipeline Health", "At-Risk Deals", "Weekly Report", "Deal Assistant"])
    
    with tab1:
        show_pipeline_health_analysis(ai_agent, deals_df)
    
    with tab2:
        show_at_risk_deals_analysis(ai_agent, deals_df, interactions_df)
    
    with tab3:
        show_weekly_report(ai_agent, deals_df, accounts_df, interactions_df)
    
    with tab4:
        show_deal_assistant(ai_agent, deals_df)

def show_pipeline_health_analysis(ai_agent, deals_df):
    """
    Display pipeline health analysis
    """
    st.markdown("### Pipeline Health Analysis")
    
    if st.button("Analyze Pipeline Health", type="primary"):
        with st.spinner("AI analyzing your pipeline..."):
            analysis = ai_agent.analyze_pipeline_health(deals_df)
        
        if analysis["status"] == "no_data":
            st.warning("No deals data available for analysis.")
            return
        
        # Health Score Display
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            create_kpi_card("Health Score", f"{analysis['pipeline_health_score']}/100", icon="🌡️")
        
        with col2:
            create_kpi_card("Total Deals", analysis["metrics"]["total_deals"], icon="🤝", color="#F59E0B")
        
        with col3:
            create_kpi_card("Pipeline Value", f"${analysis['metrics']['total_value']:,.0f}", icon="💰", color="#10B981")
        
        with col4:
            create_kpi_card("Avg Deal Size", f"${analysis['metrics']['average_deal_size']:,.0f}", icon="💎", color="#8B5CF6")

        
        # AI Insights
        if analysis["insights"]:
            st.markdown("#### AI Insights")
            for insight in analysis["insights"]:
                alert_type = insight["type"]
                if alert_type == "critical":
                    st.error(f"**{insight['title']}**\n{insight['description']}\n\n**Action:** {insight['action']}")
                elif alert_type == "warning":
                    st.warning(f"**{insight['title']}**\n{insight['description']}\n\n**Action:** {insight['action']}")
                elif alert_type == "risk":
                    st.info(f"**{insight['title']}**\n{insight['description']}\n\n**Action:** {insight['action']}")
        
        # Health Score Visualization
        st.markdown("#### Health Score Breakdown")
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = analysis['pipeline_health_score'],
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Pipeline Health"},
            delta = {'reference': 80},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "lightgreen"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig = apply_custom_chart_theme(fig)
        st.plotly_chart(fig, use_container_width=True)


def show_at_risk_deals_analysis(ai_agent, deals_df, interactions_df):
    """
    Display at-risk deals analysis
    """
    st.markdown("### At-Risk Deals Detection")
    col1, col2, col3 = st.columns(3)
    with col1:
        engagement_threshold = st.slider("Min engagement threshold", 20, 90, 50, 5)
    with col2:
        high_value_threshold = st.number_input("High-value threshold ($)", min_value=10000, value=100000, step=10000)
    with col3:
        risk_score_threshold = st.slider("Risk alert score threshold", 30, 90, 50, 5)
    
    if st.button("Identify At-Risk Deals", type="primary"):
        with st.spinner("AI analyzing deal risks..."):
            at_risk_deals = ai_agent.identify_at_risk_deals(
                deals_df,
                interactions_df,
                thresholds={
                    "engagement_threshold": engagement_threshold,
                    "high_value_threshold": high_value_threshold,
                    "risk_score_threshold": risk_score_threshold,
                },
            )
        
        if not at_risk_deals:
            st.success("No at-risk deals detected! Your pipeline looks healthy.")
            return
        
        st.warning(f"Found {len(at_risk_deals)} at-risk deals requiring attention")
        
        # Create at-risk deals table
        at_risk_df = pd.DataFrame(at_risk_deals)
        
        # Display with risk level color coding
        for i, deal in enumerate(at_risk_deals):
            risk_score = deal["risk_score"]
            if risk_score >= 80:
                risk_level = "High"
                color = "red"
            elif risk_score >= 60:
                risk_level = "Medium"
                color = "orange"
            else:
                risk_level = "Low"
                color = "yellow"
            
            with st.expander(f"Deal: {deal['deal_name']} - Risk Level: {risk_level} ({risk_score}/100)"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Account:** {deal['account']}")
                    st.write(f"**Value:** ${deal['value']:,.0f}")
                    st.write(f"**Stage:** {deal['stage']}")
                
                with col2:
                    st.write("**Risk Factors:**")
                    for factor in deal["risk_factors"]:
                        st.write(f"  - {factor}")
                
                st.write("**Recommended Action:**")
                st.info(deal["recommended_action"])
        
        # Risk score distribution chart
        if at_risk_deals:
            risk_scores = [deal["risk_score"] for deal in at_risk_deals]
            fig = px.histogram(
                x=risk_scores,
                nbins=10,
                title="Risk Score Distribution",
                labels={"x": "Risk Score", "y": "Number of Deals"}
            )
            st.plotly_chart(fig, use_container_width=True)

def show_weekly_report(ai_agent, deals_df, accounts_df, interactions_df):
    """
    Display comprehensive weekly report
    """
    st.markdown("### AI Weekly Sales Report")
    
    if st.button("Generate Weekly Report", type="primary"):
        with st.spinner("AI generating comprehensive report..."):
            report = ai_agent.generate_weekly_report(deals_df, accounts_df, interactions_df)
        
        # Executive Summary
        st.markdown("#### Executive Summary")
        st.info(report["executive_summary"])
        
        # Key Metrics
        st.markdown("#### Key Performance Metrics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            create_kpi_card("Pipeline Value", f"${report['key_metrics']['total_pipeline_value']:,.0f}", icon="💰", color="#10B981")
        
        with col2:
            create_kpi_card("Active Deals", report['key_metrics']['active_deals'], icon="🤝", color="#F59E0B")
        
        with col3:
            create_kpi_card("Avg Deal Size", f"${report['key_metrics']['average_deal_size']:,.0f}", icon="💎", color="#8B5CF6")
        
        with col4:
            create_kpi_card("Conversion Rate", f"{report['key_metrics']['conversion_rate']:.1%}", icon="🎯", color="#9333EA")

        
        # Trend Analysis
        st.markdown("#### Trend Analysis")
        trends = report["trend_analysis"]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            trend_icon = "Up" if trends["deal_velocity_trend"] == "improving" else "Down"
            st.metric("Deal Velocity", trends["deal_velocity_trend"].title())
        
        with col2:
            trend_icon = "Up" if trends["pipeline_growth"] == "positive" else "Down"
            st.metric("Pipeline Growth", trends["pipeline_growth"].title())
        
        with col3:
            st.metric("Stage Conversions", "Stable")
        
        # Action Items
        st.markdown("#### AI-Generated Action Items")
        for i, action in enumerate(report["action_items"], 1):
            st.write(f"{i}. {action}")
        
        # Forecast
        st.markdown("#### Revenue Forecast")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Next Month", f"${report['forecast']['next_month']:,.0f}")
        with col2:
            st.metric("Next Quarter", f"${report['forecast']['next_quarter']:,.0f}")
        
        st.write(f"**Confidence Level:** {report['forecast']['confidence_level']:.1%}")

def show_deal_assistant(ai_agent, deals_df):
    """
    Interactive deal assistant for individual deal guidance
    """
    st.markdown("### AI Deal Assistant")
    
    if deals_df.empty:
        st.warning("No deals available for assistance.")
        return
    
    # Deal selection
    deal_options = deals_df["Deal_Name"].unique() if "Deal_Name" in deals_df.columns else []
    selected_deal_name = st.selectbox("Select a deal for AI assistance:", deal_options)
    
    if selected_deal_name:
        # Get deal details
        deal_data = deals_df[deals_df["Deal_Name"] == selected_deal_name].iloc[0].to_dict()
        
        # Display deal overview
        st.markdown("#### Deal Intelligence Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            create_kpi_card("Value", f"${deal_data.get('Value', 0):,.0f}", icon="💰")
        
        with col2:
            create_kpi_card("Engagement", f"{deal_data.get('Engagement_Score', 0)}%", icon="🔥", color="#EF4444")
        
        with col3:
            create_kpi_card("Health", deal_data.get('Health', 'N/A'), icon="🌡️", color="#10B981")
            
        with col4:
            create_kpi_card("Last Activity", deal_data.get('Last_Activity', 'N/A'), icon="📅", color="#64748B")

        
        # Get AI suggestions
        if st.button("Get AI Recommendations", type="primary"):
            with st.spinner("AI analyzing deal..."):
                suggestions = ai_agent.suggest_optimal_next_steps(deal_data)
            
            st.markdown("#### AI-Recommended Next Steps")
            for i, suggestion in enumerate(suggestions, 1):
                st.write(f"{i}. {suggestion}")
            
            # Additional AI insights
            st.markdown("#### Deal Intelligence")
            
            # Stage-specific advice
            stage = deal_data.get("Stage", "").lower()
            if "prospecting" in stage:
                st.info("Focus on discovery and qualification. This deal needs clear pain point identification.")
            elif "qualification" in stage:
                st.info("Validate budget, authority, need, and timeline (BANT). Ensure stakeholder alignment.")
            elif "proposal" in stage:
                st.info("Present compelling value proposition. Address specific business challenges with your solution.")
            elif "negotiation" in stage:
                st.info("Focus on terms, pricing, and implementation. Prepare for executive review.")
            
            # Value-based insights
            deal_value = deal_data.get("Value", 0)
            if deal_value > 100000:
                st.warning("High-value deal detected. Consider involving senior leadership and customizing approach.")
            
            # Engagement insights
            engagement = deal_data.get("Engagement_Score", 0)
            if engagement < 60:
                st.warning("Low engagement detected. Increase touch frequency and personalize outreach.")
            elif engagement > 80:
                st.success("High engagement! Maintain momentum and focus on next steps.")
