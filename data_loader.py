# data_loader.py
import streamlit as st
from data_generator import generate_synthetic_data
from real_data_fetcher import fetch_real_data
from data_sources.pipedrive_fetcher import fetch_pipedrive_data
from data_sources.csv_loader import load_csv_data
from data_sources.call_logs_loader import load_call_logs
from data_sources.text_logs_loader import load_text_logs
from data_sources.google_sheets_fetcher import fetch_google_sheets_data
from data_sources.web_scraper_fetcher import fetch_web_scraper_data
from data_sources.aggregator import enrich_all_sources


def get_data(use_real: bool = True, source: str = "synthetic", pipedrive_token: str = None, uploaded_file=None, sheets_url=None, sheets_credentials=None, web_urls=None):
    """
    Unified data loader supporting multiple sources
    """
    if source == "pipedrive" and pipedrive_token:
        deals_df, accounts_df, interactions_df, revenue_ts = fetch_pipedrive_data(pipedrive_token)

    elif source == "hubspot":
        with st.spinner("Fetching real data from HubSpot and Gmail..."):
            deals_df, accounts_df, interactions_df, revenue_ts = fetch_real_data()
    
    elif source == "google_sheets":
        with st.spinner("Fetching data from Google Sheets..."):
            deals_df, accounts_df, interactions_df, revenue_ts = fetch_google_sheets_data(sheets_url, sheets_credentials)
    
    elif source == "web_scraper":
        with st.spinner("Scraping web data..."):
            deals_df, accounts_df, interactions_df, revenue_ts = fetch_web_scraper_data(web_urls)
    
    else:
        deals_df, accounts_df, interactions_df, revenue_ts = generate_synthetic_data()

    # Extra sources (CSV, call logs, text logs)
    try:
        csv_data = load_csv_data(uploaded_file)
    except:
        csv_data = None

    try:
        call_logs = load_call_logs()
    except:
        call_logs = None

    try:
        text_logs = load_text_logs()
    except:
        text_logs = None

    # Merge everything
    deals_df, accounts_df, interactions_df = enrich_all_sources(
        deals_df, accounts_df, interactions_df, csv_data, call_logs, text_logs
    )

    return deals_df, accounts_df, interactions_df, revenue_ts