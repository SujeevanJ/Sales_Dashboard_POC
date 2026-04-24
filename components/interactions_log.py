import streamlit as st
import pandas as pd
import plotly.express as px
from style_utils import create_kpi_card, apply_custom_chart_theme


def show_interactions_log(interactions_df):
    st.markdown("### 📡 Activity Intelligence Center")
    st.caption("Unified view: Calls + Emails + Meetings + AI Mapped Interactions")

    # ======================
    # EMPTY STATE
    # ======================
    if interactions_df is None or interactions_df.empty:
        st.info("No interactions captured yet. Connect CRM or Google Calendar to populate data.")
        return

    df = interactions_df.copy()

    # ======================
    # CLEAN DATA SAFELY
    # ======================
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Normalize Type column
    if "Type" not in df.columns:
        df["Type"] = "Unknown"

    # ======================
    # FILTER BAR
    # ======================
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])

    with col1:
        selected_types = st.multiselect(
            "Filter Activity Type",
            options=sorted(df["Type"].dropna().unique().tolist()),
            default=df["Type"].dropna().unique().tolist()
        )

    with col2:
        if "Date" in df.columns and not df.empty:
            min_date = df["Date"].min().date()
            max_date = df["Date"].max().date()
            date_range = st.date_input(
                "Filter by Date",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date
            )
        else:
            date_range = None

    with col3:
        show_meetings_only = st.checkbox("Meetings Only")

    with col4:
        sort_order = st.selectbox("Sort", ["Newest First", "Oldest First"])

    # Apply filters
    if selected_types:
        df = df[df["Type"].isin(selected_types)]

    if date_range and len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df["Date"].dt.date >= start_date) & (df["Date"].dt.date <= end_date)]

    if show_meetings_only:
        df = df[df["Type"].str.contains("Meeting|Call|Email|Demo", case=False, na=False)]

    if sort_order == "Newest First":
        df = df.sort_values("Date", ascending=False)
    else:
        df = df.sort_values("Date", ascending=True)

    # ======================
    # KPI ROW
    # ======================
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        create_kpi_card("Total Activities", len(df), icon="📊")

    with col2:
        create_kpi_card("Meetings", len(df[df["Type"].str.contains("Meeting", na=False)]), icon="🤝", color="#8B5CF6")

    with col3:
        create_kpi_card("Emails", len(df[df["Type"].str.contains("Email", na=False)]), icon="✉️", color="#4F46E5")

    with col4:
        create_kpi_card("Calls", len(df[df["Type"].str.contains("Call", na=False)]), icon="📞", color="#10B981")

    st.markdown("<br>", unsafe_allow_html=True)

    # ======================
    # TABLE VIEW (ENHANCED)
    # ======================
    st.markdown("#### 📋 Latest Activity Feed")

    def format_row(row):
        # clickable meeting link support
        if "Meeting_Link" in row and pd.notna(row["Meeting_Link"]):
            return f"🔗 {row.get('Type','')} | {row.get('Account','')} | {row.get('Summary','')} | [Join Meeting]({row['Meeting_Link']})"
        return f"{row.get('Type','')} | {row.get('Account','')} | {row.get('Summary','')}"

    display_df = df.copy()

    # Add computed column for better UX
    display_df["Quick_View"] = display_df.apply(format_row, axis=1)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.DatetimeColumn("Date"),
            "Account": st.column_config.TextColumn("Company"),
            "Type": st.column_config.TextColumn("Type"),
            "Summary": st.column_config.TextColumn("Summary"),
            "Meeting_Link": st.column_config.LinkColumn("Meeting"),
            "Quick_View": st.column_config.TextColumn("Activity Preview")
        }
    )

    st.divider()

    # ======================
    # ANALYTICS SECTION
    # ======================
    st.markdown("#### 📊 Intelligence Analytics")

    chart_col1, chart_col2 = st.columns(2)

    # ---- Type Distribution ----
    with chart_col1:
        type_counts = df["Type"].value_counts().reset_index()
        type_counts.columns = ["Type", "Count"]

        fig = px.bar(
            type_counts,
            x="Type",
            y="Count",
            color="Type",
            template="plotly_white"
        )
        fig = apply_custom_chart_theme(fig)
        st.plotly_chart(fig, use_container_width=True)

    # ---- Timeline ----
    with chart_col2:
        if "Date" in df.columns and df["Date"].notna().any():
            timeline = df.groupby(df["Date"].dt.date).size().reset_index(name="Count")
            timeline.columns = ["Date", "Count"]

            fig = px.line(
                timeline,
                x="Date",
                y="Count",
                markers=True,
                template="plotly_white"
            )
            fig = apply_custom_chart_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

    # ======================
    # COMPANY ENGAGEMENT VIEW
    # ======================
    if "Account" in df.columns:
        st.markdown("#### 🏢 Portfolio Engagement Highlights")
        company_activity = df["Account"].value_counts().reset_index()
        company_activity.columns = ["Company", "Activities"]

        fig = px.bar(
            company_activity.head(10),
            x="Company",
            y="Activities",
            color="Activities",
            template="plotly_white"
        )
        fig = apply_custom_chart_theme(fig)
        st.plotly_chart(fig, use_container_width=True)

    # ======================
    # REAL-TIME INSIGHT PANEL
    # ======================
    st.markdown("#### 🧠 AI Interaction Context")

    if len(df) > 0:
        most_active = df["Account"].mode()[0] if "Account" in df.columns else "N/A"
        most_common_type = df["Type"].mode()[0] if "Type" in df.columns else "N/A"

        st.info(f"""
        🔥 **Engagement Update:** Current velocity is highest for **{most_active}**  
        📌 **Channel Focus:** Most communications are happening via **{most_common_type}**
        """)

    # ======================
    # FUTURE READY HOOK
    # ======================
    st.caption("✔ Real-time integrated | ✔ AI-Ready Analytics")