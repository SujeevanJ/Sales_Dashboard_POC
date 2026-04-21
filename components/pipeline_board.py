# components/pipeline_board.py
import streamlit as st
import plotly.express as px

def show_pipeline_board(deals_df):
    st.subheader("Pipeline Board")

    if deals_df.empty:
        st.warning("No deals found in the selected data source.")
        return

    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_pipeline = deals_df["Value"].sum()
        st.metric("Total Pipeline", f"${total_pipeline:,.0f}")
    with col2:
        st.metric("Active Deals", len(deals_df))
    with col3:
        won_deals = len(deals_df[deals_df["Stage"] == "Closed-Won"]) if "Closed-Won" in deals_df["Stage"].values else 0
        st.metric("Closed Won", won_deals)
    with col4:
        win_rate = round((won_deals / len(deals_df)) * 100, 1) if len(deals_df) > 0 else 0
        st.metric("Win Rate", f"{win_rate}%")

    # Pipeline Table
    st.dataframe(
        deals_df.sort_values("Value", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Value": st.column_config.NumberColumn("Deal Value", format="$%d"),
            "Close_Date": st.column_config.DateColumn("Close Date"),
            "Engagement_Score": st.column_config.ProgressColumn("Engagement", min_value=0, max_value=100),
        }
    )

    # Stage breakdown chart
    st.subheader("Pipeline by Stage")
    stage_counts = deals_df["Stage"].value_counts().reset_index()
    stage_counts.columns = ["Stage", "Count"]
    
    fig = px.bar(
        stage_counts, 
        x="Stage", 
        y="Count",
        title="Deals by Stage",
        color="Stage"
    )
    st.plotly_chart(fig, use_container_width=True)