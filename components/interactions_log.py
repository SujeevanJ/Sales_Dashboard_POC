import streamlit as st
import pandas as pd
import plotly.express as px


def show_interactions_log(interactions_df):
    st.subheader("📡 Sales Activity Intelligence Center")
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
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        selected_types = st.multiselect(
            "Filter Activity Type",
            options=sorted(df["Type"].dropna().unique().tolist()),
            default=df["Type"].dropna().unique().tolist()
        )

    with col2:
        show_meetings_only = st.checkbox("Meetings Only")

    with col3:
        sort_order = st.selectbox("Sort", ["Newest First", "Oldest First"])

    # Apply filters
    if selected_types:
        df = df[df["Type"].isin(selected_types)]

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
        st.metric("Total Activities", len(df))

    with col2:
        st.metric("Meetings", len(df[df["Type"].str.contains("Meeting", na=False)]))

    with col3:
        st.metric("Emails", len(df[df["Type"].str.contains("Email", na=False)]))

    with col4:
        st.metric("Calls", len(df[df["Type"].str.contains("Call", na=False)]))

    st.divider()

    # ======================
    # TABLE VIEW (ENHANCED)
    # ======================
    st.markdown("### 📋 Activity Feed")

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
    st.subheader("📊 Interaction Analytics")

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
            title="Activity Distribution"
        )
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
                title="Activity Timeline"
            )
            st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # ======================
    # COMPANY ENGAGEMENT VIEW
    # ======================
    st.subheader("🏢 Engagement by Company")

    if "Account" in df.columns:
        company_activity = df["Account"].value_counts().reset_index()
        company_activity.columns = ["Company", "Activities"]

        fig = px.bar(
            company_activity.head(10),
            x="Company",
            y="Activities",
            color="Activities",
            title="Top Active Companies"
        )
        st.plotly_chart(fig, use_container_width=True)

    # ======================
    # REAL-TIME INSIGHT PANEL
    # ======================
    st.divider()
    st.subheader("🧠 AI Activity Insights")

    if len(df) > 0:
        most_active = df["Account"].mode()[0] if "Account" in df.columns else "N/A"
        most_common_type = df["Type"].mode()[0] if "Type" in df.columns else "N/A"

        st.success(f"""
        🔥 Most Active Company: **{most_active}**  
        📌 Most Common Activity: **{most_common_type}**
        """)

    # ======================
    # FUTURE READY HOOK
    # ======================
    st.caption("✔ Real-time compatible | ✔ Google Meet ready | ✔ CRM synced | ✔ AI-ready")