# components/interactions_log.py
import streamlit as st

def show_interactions_log(interactions_df):
    st.subheader("📬 Captured Interactions (Calls + Emails)")
    st.caption("Automated Data Capture Engine")

    if interactions_df.empty:
        st.info("No interactions captured yet.")
        return

    # Nice column configuration
    st.dataframe(
        interactions_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.DateColumn("Date"),
            "Account": st.column_config.TextColumn("Account", width="medium"),
            "Type": st.column_config.TextColumn("Type", width="small"),
            "Contact": st.column_config.TextColumn("Contact"),
            "Summary": st.column_config.TextColumn("Summary", width="large"),
            "Mapped_By_AI": st.column_config.TextColumn("Mapping"),
        }
    )

    # Summary stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Interactions", len(interactions_df))
    with col2:
        email_count = len(interactions_df[interactions_df["Type"] == "Email"])
        st.metric("Emails", email_count)
    with col3:
        call_count = len(interactions_df[interactions_df["Type"] == "Call"])
        st.metric("Calls", call_count)