# data_sources/google_sheets_fetcher.py
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import Request
import streamlit as st
import json
import random
from datetime import datetime, timedelta

def fetch_google_sheets_data(sheet_url=None, credentials_json=None):
    """
    Fetch sales data from Google Sheets
    """
    if not sheet_url:
        st.error("Please provide a Google Sheets URL")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    
    try:
        # Try to use provided credentials or default to service account
        if credentials_json:
            credentials_info = json.loads(credentials_json)
            creds = Credentials.from_service_account_info(credentials_info)
        else:
            # Try to use default credentials or service account
            try:
                creds = Credentials.from_service_account_file(
                    "credentials.json", 
                    scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"]
                )
            except:
                # Fallback to mock data if no credentials
                st.warning("No Google Sheets credentials found. Using sample data.")
                return _generate_sample_sheets_data()
        
        # Authenticate and open the sheet
        gc = gspread.authorize(creds)
        spreadsheet = gc.open_by_url(sheet_url)
        
        # Get the first worksheet
        worksheet = spreadsheet.worksheet[0]
        data = worksheet.get_all_records()
        
        if not data:
            st.warning("No data found in the Google Sheet")
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(data)
        st.success(f"Successfully loaded {len(df)} rows from Google Sheets")
        
        # Transform to expected format
        deals_df, accounts_df, interactions_df = _transform_sheets_data(df)
        
        # Generate revenue time series
        revenue_ts = _generate_sheets_revenue_ts(deals_df)
        
        return deals_df, accounts_df, interactions_df, revenue_ts
        
    except Exception as e:
        st.error(f"Error fetching Google Sheets data: {str(e)}")
        st.info("Using sample data for demonstration...")
        return _generate_sample_sheets_data()

def _transform_sheets_data(df):
    """
    Transform Google Sheets data to expected format
    """
    deals_df = pd.DataFrame()
    accounts_df = pd.DataFrame()
    interactions_df = pd.DataFrame()
    
    # Map common column names to expected format
    column_mapping = {
        # Deal columns
        'deal_name': 'Deal_Name',
        'dealname': 'Deal_Name',
        'opportunity': 'Deal_Name',
        'company': 'Account',
        'account_name': 'Account',
        'client': 'Account',
        'stage': 'Stage',
        'deal_stage': 'Stage',
        'status': 'Stage',
        'value': 'Value',
        'amount': 'Value',
        'price': 'Value',
        'revenue': 'Value',
        'close_date': 'Close_Date',
        'expected_close': 'Close_Date',
        'engagement': 'Engagement_Score',
        'engagement_score': 'Engagement_Score',
        # Account columns
        'industry': 'Industry',
        'sector': 'Industry',
        'arr': 'ARR',
        'annual_revenue': 'ARR',
        'health': 'Health',
        'domain': 'Domain',
        'website': 'Domain',
        # Interaction columns
        'date': 'Date',
        'activity_date': 'Date',
        'type': 'Type',
        'activity_type': 'Type',
        'contact': 'Contact',
        'person': 'Contact',
        'notes': 'Summary',
        'description': 'Summary'
    }
    
    # Rename columns
    df_renamed = df.rename(columns=column_mapping)
    
    # Create deals data
    if 'Deal_Name' in df_renamed.columns or 'Account' in df_renamed.columns:
        deals_data = []
        for _, row in df_renamed.iterrows():
            deal = {
                "Deal_ID": f"GS_{random.randint(1000, 9999)}",
                "Account": row.get("Account", "Unknown Account"),
                "Deal_Name": row.get("Deal_Name", f"Deal from {row.get('Account', 'Unknown')}"),
                "Stage": row.get("Stage", "Prospecting"),
                "Value": _safe_numeric(row.get("Value", random.randint(10000, 100000))),
                "Close_Date": row.get("Close_Date", (datetime.now() + timedelta(days=random.randint(30, 90))).strftime("%Y-%m-%d")),
                "Health": "Good",
                "Risk_Alerts": "",
                "Engagement_Score": _safe_numeric(row.get("Engagement_Score", random.randint(60, 95))),
                "Playbook_Adherence": f"{random.randint(70, 95)}%",
                "Last_Activity": datetime.now().strftime("%Y-%m-%d"),
                "Competitor_Signals": ""
            }
            deals_data.append(deal)
        
        deals_df = pd.DataFrame(deals_data)
    
    # Create accounts data
    if 'Account' in df_renamed.columns:
        accounts_data = []
        for account in df_renamed['Account'].unique():
            if pd.notna(account):
                acc = {
                    "Account": account,
                    "Industry": row.get("Industry", "Technology") if not pd.isna(row.get("Industry", "")) else "Technology",
                    "ARR": _safe_numeric(row.get("ARR", random.randint(50000, 500000))),
                    "Health": random.choice(["Good", "At Risk", "Critical"]),
                    "Engagement_Score": random.randint(60, 95),
                    "Domain": row.get("Domain", "")
                }
                accounts_data.append(acc)
        
        accounts_df = pd.DataFrame(accounts_data)
    
    # Create interactions data
    if 'Date' in df_renamed.columns or 'Type' in df_renamed.columns:
        interactions_data = []
        for _, row in df_renamed.iterrows():
            interaction = {
                "Date": row.get("Date", datetime.now().strftime("%Y-%m-%d")),
                "Type": row.get("Type", "Meeting"),
                "Account": row.get("Account", "Unknown"),
                "Deal_ID": None,
                "Contact": row.get("Contact", "Unknown"),
                "Summary": row.get("Summary", "Activity from Google Sheets"),
                "Mapped_By_AI": "Google Sheets"
            }
            interactions_data.append(interaction)
        
        interactions_df = pd.DataFrame(interactions_data)
    
    return deals_df, accounts_df, interactions_df

def _generate_sheets_revenue_ts(deals_df):
    """
    Generate revenue time series from Google Sheets deals data
    """
    if deals_df.empty:
        return pd.DataFrame()
    
    # Generate sample revenue data based on deals
    dates = pd.date_range(start=datetime.now() - pd.Timedelta(days=90), periods=13, freq="7D")
    base_revenue = deals_df["Value"].sum() / 4 if not deals_df.empty else 100000
    
    revenue_data = {
        "Week": dates.strftime("%Y-%m-%d"),
        "Captured_Revenue": [base_revenue + random.randint(-20000, 30000) for _ in range(13)],
        "Target_Revenue": [base_revenue * 1.2 + random.randint(-10000, 20000) for _ in range(13)]
    }
    
    return pd.DataFrame(revenue_data)

def _safe_numeric(value, default=0):
    """
    Safely convert to numeric
    """
    try:
        if pd.isna(value) or value == "":
            return default
        return float(value)
    except:
        return default

def _generate_sample_sheets_data():
    """
    Generate sample Google Sheets data for demonstration
    """
    st.info("Using sample Google Sheets data for demonstration")
    
    # Sample deals
    deals_data = []
    companies = ["TechCorp", "DataSystems", "CloudNet", "AI Solutions", "StartupX"]
    
    for i, company in enumerate(companies):
        deal = {
            "Deal_ID": f"GS_SAMPLE_{i+1}",
            "Account": company,
            "Deal_Name": f"Enterprise Deal - {company}",
            "Stage": random.choice(["Prospecting", "Qualification", "Proposal", "Negotiation"]),
            "Value": random.randint(50000, 200000),
            "Close_Date": (datetime.now() + timedelta(days=random.randint(30, 120))).strftime("%Y-%m-%d"),
            "Health": random.choice(["Good", "At Risk", "Critical"]),
            "Risk_Alerts": random.choice(["", "Competitor mentioned", "Budget concerns"]),
            "Engagement_Score": random.randint(60, 95),
            "Playbook_Adherence": f"{random.randint(70, 95)}%",
            "Last_Activity": datetime.now().strftime("%Y-%m-%d"),
            "Competitor_Signals": ""
        }
        deals_data.append(deal)
    
    deals_df = pd.DataFrame(deals_data)
    
    # Sample accounts
    accounts_data = []
    for company in companies:
        account = {
            "Account": company,
            "Industry": random.choice(["Technology", "Healthcare", "Finance", "Retail"]),
            "ARR": random.randint(100000, 1000000),
            "Health": random.choice(["Good", "At Risk", "Critical"]),
            "Engagement_Score": random.randint(60, 95),
            "Domain": f"www.{company.lower().replace(' ', '')}.com"
        }
        accounts_data.append(account)
    
    accounts_df = pd.DataFrame(accounts_data)
    
    # Sample interactions
    interactions_data = []
    for i in range(10):
        interaction = {
            "Date": (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d"),
            "Type": random.choice(["Meeting", "Call", "Email", "Demo"]),
            "Account": random.choice(companies),
            "Deal_ID": f"GS_SAMPLE_{random.randint(1, 5)}",
            "Contact": f"Contact {i+1}",
            "Summary": f"Sample interaction from Google Sheets data",
            "Mapped_By_AI": "Google Sheets"
        }
        interactions_data.append(interaction)
    
    interactions_df = pd.DataFrame(interactions_data)
    
    # Sample revenue
    revenue_ts = pd.DataFrame({
        "Week": pd.date_range(start=datetime.now() - pd.Timedelta(days=90), periods=13, freq="7D").strftime("%Y-%m-%d"),
        "Captured_Revenue": [random.randint(80000, 150000) for _ in range(13)],
        "Target_Revenue": [random.randint(100000, 180000) for _ in range(13)]
    })
    
    return deals_df, accounts_df, interactions_df, revenue_ts
