import streamlit as st
import pandas as pd
from data_loader import get_data
from components.pipeline_board import show_pipeline_board
from components.revenue_dashboard import show_revenue_dashboard
from components.account_board import show_account_board
from components.interactions_log import show_interactions_log
from components.ai_insights_dashboard import show_ai_insights_dashboard
from components.company_selector import show_company_selector, show_company_tabs
from utils import get_ai_suggestion, get_account_brief
from data_sources.google_calendar_fetcher import sync_calendar_to_company_db
from company_database import company_db

from style_utils import inject_modern_css, create_kpi_card

st.set_page_config(page_title="Sales Unified View", layout="wide")
inject_modern_css()

st.markdown('<div class="main-title">📊 Sales Data Unified View</div>', unsafe_allow_html=True)
st.markdown('<div style="color: #64748B; margin-bottom: 2rem; font-weight: 500;">Revenue & Pipeline Intelligence | AI-Powered | Multi-CRM Support</div>', unsafe_allow_html=True)


# ====================== SIDEBAR ======================
with st.sidebar:
    st.header("🔑 Settings")
    st.info("✅ Groq API is now configured automatically")
    st.caption("AI features are ready to use")

    uploaded_file = st.file_uploader("Upload CSV/Excel (Deals)", type=["csv", "xlsx"])

    st.divider()
    st.header("View Mode")
    view_mode = st.radio(
        "Choose Dashboard View",
        ["Traditional View", "Company-Centric View"],
        index=0,
        help="Switch between traditional pipeline view and company-focused view"
    )
    
    st.divider()
    st.header("Calendar Integration")
    if st.button("Sync Google Calendar", help="Sync meetings to company database"):
        with st.spinner("Syncing calendar..."):
            try:
                sync_result = sync_calendar_to_company_db(company_db)
                st.success(
                    f"Synced {sync_result['meetings_synced']} meetings and "
                    f"{sync_result['communications_synced']} communications."
                )
            except Exception as exc:
                if hasattr(company_db, "update_sync_status"):
                    company_db.update_sync_status(
                        "google_calendar",
                        "failed",
                        {"error": str(exc)},
                    )
                st.error(f"Calendar sync failed: {exc}")

    if hasattr(company_db, "get_sync_status"):
        status = company_db.get_sync_status("google_calendar")
        st.caption("Sync Status")
        if status.get("status") == "success":
            st.success(f"Last sync: {str(status.get('last_synced_at', 'N/A'))[:19]}")
            details = status.get("details", {})
            st.write(
                f"Meetings: {details.get('meetings_synced', 0)} | "
                f"Comms: {details.get('communications_synced', 0)}"
            )
        elif status.get("status") == "failed":
            st.error(f"Last sync failed: {str(status.get('last_synced_at', 'N/A'))[:19]}")
            st.caption(status.get("details", {}).get("error", "Unknown error"))
        else:
            st.info("Calendar has not been synced yet.")
    
    st.divider()
    st.header("Data Source")
    data_source = st.selectbox(
        "Choose Data Source",
        ["Synthetic Data", "HubSpot + Gmail", "Pipedrive CRM", "Google Sheets", "Web Scraper"],
        index=0
    )

    pipedrive_token = None
    sheets_url = None
    sheets_credentials = None
    web_urls = None
    
    if data_source == "Pipedrive CRM":
        pipedrive_token = st.text_input("Pipedrive API Token", type="password")
    
    elif data_source == "Google Sheets":
        st.write("**Google Sheets Configuration**")
        
        # Sample URL option
        use_sample = st.checkbox("Use Sample Google Sheets Data", value=True)
        
        if use_sample:
            sheets_url = "https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit?usp=sharing"
            st.info("Using sample Google Sheets with demo sales data")
        else:
            sheets_url = st.text_input("Google Sheets URL", 
                                     value="https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit?usp=sharing",
                                     help="URL of your Google Sheet")
        
        sheets_credentials = st.text_area("Service Account Credentials (JSON)", 
                                       help="Optional: Paste your Google Sheets service account JSON credentials")
        
        with st.expander("Google Sheets Setup Instructions"):
            st.markdown("""
            **How to use Google Sheets integration:**
            
            1. **Use Sample Data**: Check the box above to use our demo sheet
            2. **Create Your Own**: Make a Google Sheet with columns like:
               - Deal_Name, Account, Stage, Value, Close_Date, Engagement_Score
            3. **Share Sheet**: If private, share with service account email
            4. **Enter URL**: Paste your sheet URL in the field above
            
            **Expected Format:**
            ```
            Deal_Name | Account | Stage | Value | Close_Date | Engagement_Score
            Enterprise Deal - TechCorp | TechCorp | Proposal | 150000 | 2024-06-15 | 85
            ```
            """)
    
    elif data_source == "Web Scraper":
        st.write("**Web Scraper Configuration**")
        
        # Sample URLs option
        use_sample_urls = st.checkbox("Use Sample URLs", value=True)
        
        if use_sample_urls:
            sample_urls = [
                "https://techcrunch.com",
                "https://news.ycombinator.com", 
                "https://www.crunchbase.com",
                "https://www.producthunt.com",
                "https://www.indiehackers.com"
            ]
            web_urls_input = "\n".join(sample_urls)
            st.info("Using sample URLs for tech industry intelligence")
        else:
            web_urls_input = st.text_area("Target URLs (one per line)", 
                                         value="https://techcrunch.com\nhttps://news.ycombinator.com",
                                         help="Enter URLs to scrape for sales intelligence data")
        
        if web_urls_input:
            web_urls = [url.strip() for url in web_urls_input.split('\n') if url.strip()]
        
        scrape_type = st.selectbox("Scrape Type", 
                                  ["Company Info", "Market Trends", "Competitor Data", "General Business Data"],
                                  help="Choose what type of data to extract")
        
        with st.expander("Web Scraper Setup Instructions"):
            st.markdown("""
            **How to use Web Scraper integration:**
            
            1. **Use Sample URLs**: Check the box above to use our curated list
            2. **Custom URLs**: Enter your own target URLs (one per line)
            3. **Choose Scrape Type**: Select what kind of data to extract
            
            **Sample URLs included:**
            - **TechCrunch**: Tech industry news and funding announcements
            - **Hacker News**: Startup discussions and technology trends  
            - **Crunchbase**: Company information and funding data
            - **Product Hunt**: New product launches and innovations
            - **Indie Hackers**: Startup stories and revenue insights
            
            **Scrape Types:**
            - **Company Info**: Business details, descriptions, pricing
            - **Market Trends**: Industry news and market movements
            - **Competitor Data**: Competitive intelligence and analysis
            - **General Business Data**: Broad business insights
            """)


        st.divider()
st.header("📅 Live Meeting & Logging")

tab_meet, tab_log = st.tabs(["Create Meeting", "Log Completed Meeting"])

with tab_meet:
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        company_name = st.text_input("Target Company", value="Acme Corp", key="meet_company")
        customer_email = st.text_input("Customer Email", value="126003270@sastra.ac.in")
    with col_c2:
        rep_email = st.text_input("Representative Email", value="sujeevanj05@gmail.com")
        meeting_summary = st.text_input("Meeting Title", value=f"Sales Demo - {company_name}")

    st.markdown("##### 🕒 Schedule Session")
    col_t1, col_t2, col_t3 = st.columns(3)
    import datetime as dt_root
    with col_t1:
        meet_date = st.date_input("Date", dt_root.date.today())
    with col_t2:
        meet_time = st.time_input("Start Time", dt_root.time(10, 0))
    with col_t3:
        duration_mins = st.number_input("Duration (minutes)", min_value=15, value=60, step=15)

    if st.button("🚀 Create & Schedule Google Meet", type="primary"):
        from data_sources.google_meet_creator import create_google_meeting
        import datetime
        
        # Combine date and time and add IST offset (+05:30)
        start_dt = datetime.datetime.combine(meet_date, meet_time)
        end_dt = start_dt + datetime.timedelta(minutes=duration_mins)
        
        # Format as ISO strings with offset
        start_iso = start_dt.strftime("%Y-%m-%dT%H:%M:%S+05:30")
        end_iso = end_dt.strftime("%Y-%m-%dT%H:%M:%S+05:30")
        
        attendees = [rep_email, customer_email]

        with st.spinner("Generating Google Meet link and updating calendar..."):
            try:
                meeting = create_google_meeting(
                    summary=meeting_summary,
                    description=f"Sales discussion and product demonstration for {company_name}",
                    start_time=start_iso,
                    end_time=end_iso,
                    attendees=attendees
                )

                # Persist to local company_db
                company_db.add_meeting(company_name, {
                    "title": meeting_summary,
                    "date": start_iso,
                    "duration": duration_mins,
                    "meeting_link": meeting["meet_link"],
                    "customer_attendees": [{"email": customer_email, "name": "Customer"}],
                    "our_representatives": [{"email": rep_email, "name": "Sales Rep"}],
                    "meeting_type": "Google Meet"
                })

                st.success(f"✅ Meeting successfully scheduled for {meet_date} at {meet_time}!")
                
                # --- NEW: One-Click Email Invite ---
                subject = f"Meeting Invitation: {meeting_summary}"
                body = f"Hi,\n\nI've scheduled our meeting. Looking forward to discussing the next steps.\n\nYou can join the Google Meet here: {meeting['meet_link']}\n\nDate: {meet_date}\nTime: {meet_time}\n\nBest regards,"
                
                # Encode for URL
                import urllib.parse
                safe_subject = urllib.parse.quote(subject)
                safe_body = urllib.parse.quote(body)
                
                # Use Gmail Web link to force opening in browser/Gmail instead of Outlook
                gmail_link = f"https://mail.google.com/mail/?view=cm&fs=1&to={customer_email}&su={safe_subject}&body={safe_body}"
                
                col_res1, col_res2 = st.columns(2)
                with col_res1:
                    st.markdown(f"#### 🔗 [Join Meeting]({meeting['meet_link']})")
                with col_res2:
                    st.markdown(f"#### 📧 [Send Invite (Gmail)]({gmail_link})")
                
                st.caption(f"Invite details saved for: {company_name}")
                st.balloons()
            except Exception as e:
                st.error(f"Failed to create meeting: {str(e)}")

with tab_log:
    log_company = st.text_input("Company Name", value="Acme Corp", key="log_company")
    duration = st.number_input("Duration (minutes)", min_value=1, value=60)
    basic_content = st.text_area("Basic Content of Call")
    short_summary = st.text_input("Short Summary")
    
    if st.button("Log Meeting Details"):
        import datetime
        import uuid
        interaction_data = {
            "interaction_id": f"INT-{datetime.datetime.now().timestamp()}",
            "Date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "Type": "Meeting",
            "Account": log_company,
            "Summary": short_summary,
            "Duration": duration,
            "Content": basic_content,
            "Contact": ""
        }
        company_db.add_interaction(interaction_data)
        st.success("Meeting details logged in database.")
# ====================== LOAD DATA ======================
source_map = {
    "Synthetic Data": "synthetic",
    "HubSpot + Gmail": "hubspot",
    "Pipedrive CRM": "pipedrive",
    "Google Sheets": "google_sheets",
    "Web Scraper": "web_scraper"
}

source_key = source_map[data_source]

deals_df, accounts_df, interactions_df, revenue_ts = get_data(
    use_real=True,
    source=source_key,
    pipedrive_token=pipedrive_token,
    uploaded_file=uploaded_file,
    sheets_url=sheets_url,
    sheets_credentials=sheets_credentials,
    web_urls=web_urls
)

# Merge company_db interactions into interactions_df
db_interactions = []
for company in company_db.get_all_companies():
    for int_data in company_db.get_company_data(company).get("interactions", []):
        db_interactions.append(int_data)
        
if db_interactions:
    db_df = pd.DataFrame(db_interactions)
    if interactions_df is None or interactions_df.empty:
        interactions_df = db_df
    else:
        interactions_df = pd.concat([interactions_df, db_df], ignore_index=True)

def _extract_company_options(deals, accounts, interactions):
    companies = set(company_db.get_all_companies())
    if deals is not None and not deals.empty and "Account" in deals.columns:
        companies.update(
            deals["Account"].dropna().astype(str).str.strip().tolist()
        )
    if accounts is not None and not accounts.empty and "Account" in accounts.columns:
        companies.update(
            accounts["Account"].dropna().astype(str).str.strip().tolist()
        )
    if interactions is not None and not interactions.empty and "Account" in interactions.columns:
        companies.update(
            interactions["Account"].dropna().astype(str).str.strip().tolist()
        )
    return ["All Companies"] + sorted([c for c in companies if c])

company_options = _extract_company_options(deals_df, accounts_df, interactions_df)
selected_company_filter = st.selectbox(
    "🏢 Focus Company",
    options=company_options,
    index=0,
    help="Filter the full dashboard to one company and see only relevant interactions and analytics.",
)

if selected_company_filter != "All Companies":
    if deals_df is not None and not deals_df.empty and "Account" in deals_df.columns:
        deals_df = deals_df[deals_df["Account"] == selected_company_filter].copy()
    if accounts_df is not None and not accounts_df.empty and "Account" in accounts_df.columns:
        accounts_df = accounts_df[accounts_df["Account"] == selected_company_filter].copy()
    if interactions_df is not None and not interactions_df.empty and "Account" in interactions_df.columns:
        interactions_df = interactions_df[interactions_df["Account"] == selected_company_filter].copy()
    st.info(f"Showing analytics for: {selected_company_filter}")

# ====================== FILTERS ======================
# Dynamic stage options based on actual data
stage_options = ["Prospecting", "Qualification", "Proposal", "Negotiation", "Closed-Won", "Closed-Lost"]
if deals_df is not None and not deals_df.empty and "Stage" in deals_df.columns:
    # Add actual stages from data if they're different
    actual_stages = [s for s in deals_df["Stage"].unique() if s not in stage_options]
    stage_options.extend(actual_stages)

stage_filter = st.multiselect(
    "Deal Stage", 
    stage_options,
    default=[]  # Don't filter by default to show all data
)

# New search and value filters
col_f1, col_f2 = st.columns(2)
with col_f1:
    search_query = st.text_input("🔍 Search deals by name or account", placeholder="Type to filter...")
with col_f2:
    if deals_df is not None and not deals_df.empty and "Value" in deals_df.columns:
        min_val = float(deals_df["Value"].min())
        max_val = float(deals_df["Value"].max())
        if min_val < max_val:
            value_range = st.slider("💰 Deal Value Range", min_val, max_val, (min_val, max_val))
        else:
            value_range = (min_val, max_val)
    else:
        value_range = (0.0, 1000000.0)

# ====================== FILTERING ======================
if deals_df is None or deals_df.empty:
    filtered_deals = pd.DataFrame()
    st.warning("No deals data received from the selected source.")
else:
    # Basic stage filter
    if stage_filter:
        filtered_deals = deals_df[deals_df["Stage"].isin(stage_filter)].copy()
    else:
        filtered_deals = deals_df.copy()
    
    # Apply search filter
    if search_query:
        search_query = search_query.lower()
        query_mask = (
            filtered_deals["Deal_Name"].astype(str).str.lower().str.contains(search_query) |
            filtered_deals["Account"].astype(str).str.lower().str.contains(search_query)
        )
        filtered_deals = filtered_deals[query_mask]
    
    # Apply value range filter
    if not filtered_deals.empty and "Value" in filtered_deals.columns:
        filtered_deals["Value"] = pd.to_numeric(filtered_deals["Value"], errors="coerce")
        filtered_deals = filtered_deals[
            (filtered_deals["Value"] >= value_range[0]) & 
            (filtered_deals["Value"] <= value_range[1])
        ]

    st.success(f"Matched {len(filtered_deals)} deals")

# Safe numeric conversion
if not filtered_deals.empty:
    if "Value" in filtered_deals.columns:
        filtered_deals["Value"] = pd.to_numeric(filtered_deals["Value"], errors="coerce")
    if "Engagement_Score" in filtered_deals.columns:
        filtered_deals["Engagement_Score"] = pd.to_numeric(filtered_deals["Engagement_Score"], errors="coerce")

# ====================== KPI ROW ======================
col1, col2, col3, col4 = st.columns(4)
with col1:
    total_pipeline = filtered_deals["Value"].sum() if not filtered_deals.empty and "Value" in filtered_deals.columns else 0
    create_kpi_card("Total Pipeline", f"${total_pipeline:,.0f}", icon="💰", color="#4F46E5")

with col2:
    if not filtered_deals.empty and "Stage" in filtered_deals.columns:
        won_deals = len(filtered_deals[filtered_deals["Stage"].str.contains("Won", na=False)])
        total_deals = len(filtered_deals)
        win_rate = (won_deals / total_deals * 100) if total_deals > 0 else 0
        create_kpi_card("Win Rate", f"{win_rate:.1f}%", icon="📈", color="#10B981")
    else:
        create_kpi_card("Win Rate", "0%", icon="📈", color="#10B981")

with col3:
    create_kpi_card("Active Deals", len(filtered_deals), icon="🤝", color="#F59E0B")

with col4:
    avg_engagement = filtered_deals["Engagement_Score"].mean() if not filtered_deals.empty and "Engagement_Score" in filtered_deals.columns else 0
    create_kpi_card("Avg Engagement", f"{avg_engagement:.0f}%", delta="-1.2%", icon="🔥", color="#EF4444")


st.divider()

# ====================== CONDITIONAL VIEW RENDERING ======================
if view_mode == "Company-Centric View":
    # Company-centric view
    selected_company = (
        selected_company_filter
        if selected_company_filter != "All Companies"
        else show_company_selector()
    )
    if selected_company:
        show_company_tabs(selected_company)
else:
    # Traditional view (existing functionality)
    # ====================== EXPORT & ACTIONS ======================
    exp_col1, exp_col2 = st.columns([1, 4])
    with exp_col1:
        if not filtered_deals.empty:
            csv = filtered_deals.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Export Deals to CSV",
                data=csv,
                file_name="filtered_deals.csv",
                mime="text/csv",
                help="Download the currently filtered deals as a CSV file"
            )
    
    # ====================== TABS ======================
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Pipeline Board", "Revenue Dashboard", "Account Board", "Interactions", "AI Insights"])

    with tab1:
        show_pipeline_board(filtered_deals)

        st.subheader("AI Deal Analysis")
        if not filtered_deals.empty and "Deal_ID" in filtered_deals.columns:
            selected_deal_id = st.selectbox(
                "Select a Deal for AI Analysis",
                options=filtered_deals["Deal_ID"].dropna().unique(),
                key="deal_selector"
            )
            selected_deal = filtered_deals[filtered_deals["Deal_ID"] == selected_deal_id].iloc[0].to_dict()

            if st.button(" Get AI Recommendation", type="primary"):
                with st.spinner("AI analyzing..."):
                    suggestion = get_ai_suggestion(selected_deal)
                    st.markdown("### AI Recommendation")
                    st.markdown(suggestion)
        else:
            st.info("No deals available for analysis.")

    with tab2:
        show_revenue_dashboard(revenue_ts)

    with tab3:
        show_account_board(accounts_df, interactions_df)

        st.subheader("AI Account Brief")
        if not accounts_df.empty:
            selected_acc = st.selectbox("Select Account", options=accounts_df["Account"].unique(), key="acc_brief")
            acc_row = accounts_df[accounts_df["Account"] == selected_acc].iloc[0].to_dict()
            if st.button("Get AI Account Brief", type="primary"):
                with st.spinner("Generating brief..."):
                    brief = get_account_brief(acc_row)
                    st.markdown(brief)

    with tab4:
        show_interactions_log(interactions_df)

    with tab5:
        show_ai_insights_dashboard(filtered_deals, accounts_df, interactions_df)

# Refresh
if data_source in ["HubSpot + Gmail", "Pipedrive CRM", "Google Sheets", "Web Scraper"]:
    if st.button("Refresh Real Data Now"):
        st.rerun()

st.caption("✅ Sales Unified Dashboard | Powered by HubSpot + Gmail + Pipedrive + Groq")