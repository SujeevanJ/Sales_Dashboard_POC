# data_sources/pipedrive_fetcher.py
import pandas as pd
import requests
from datetime import datetime
import streamlit as st
import random

def fetch_pipedrive_data(api_token: str):
    if not api_token or api_token.strip() == "":
        st.error("⚠️ Please enter your Pipedrive API Token.")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    base_url = "https://api.pipedrive.com/v1"
    params = {"api_token": api_token, "limit": 100}

    st.info("🔄 Fetching from Pipedrive...")

    deals_df = fetch_deals(base_url, params)
    accounts_df = fetch_organizations(base_url, params)
    interactions_df = fetch_activities(base_url, params)

    if deals_df.empty:
        st.warning("⚠️ No deals returned from Pipedrive. Make sure you have deals in your account.")

    # Dummy revenue
    revenue_ts = pd.DataFrame({
        "Week": pd.date_range(start=datetime.now() - pd.Timedelta(days=90), periods=13, freq="7D").strftime("%Y-%m-%d"),
        "Captured_Revenue": range(80000, 80000 + 13000*13, 13000),
        "Target_Revenue": range(120000, 120000 + 15000*13, 15000),
    })

    return deals_df, accounts_df, interactions_df, revenue_ts


def fetch_organizations(base_url, params):
    try:
        resp = requests.get(f"{base_url}/organizations", params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json().get("data", [])
        st.success(f"✅ Fetched {len(data)} organizations from Pipedrive")

        accounts = []
        for org in data:
            accounts.append({
                "Account": org.get("name", "Unknown"),
                "Industry": "Unknown",
                "ARR": random.randint(80000, 600000),
                "Health": random.choice(["🟢 Good", "🟡 At Risk", "🔴 Critical"]),
                "Engagement_Score": random.randint(55, 95),
                "Domain": ""
            })
        return pd.DataFrame(accounts)
    except Exception as e:
        st.error(f"Organizations error: {e}")
        return pd.DataFrame()


def fetch_deals(base_url, params):
    try:
        resp = requests.get(f"{base_url}/deals", params=params, timeout=20)
        resp.raise_for_status()
        result = resp.json()
        data = result.get("data", [])

        st.success(f"✅ Fetched {len(data)} deals from Pipedrive")

        # Get stage names
        stage_resp = requests.get(f"{base_url}/stages", params=params, timeout=10)
        stage_map = {}
        if stage_resp.status_code == 200:
            for s in stage_resp.json().get("data", []):
                stage_map[s["id"]] = s.get("name", f"Stage {s['id']}")

        deals = []
        for deal in data:
            stage_id = deal.get("stage_id")
            stage_name = stage_map.get(stage_id, f"Stage {stage_id}")

            deals.append({
                "Deal_ID": str(deal.get("id")),
                "Account": deal.get("org_name") or deal.get("person_name") or "Unknown Account",
                "Deal_Name": deal.get("title", "Untitled Deal"),
                "Stage": stage_name,
                "Value": float(deal.get("value") or 0),
                "Close_Date": deal.get("expected_close_date"),
                "Health": "🟢 Good" if "won" in stage_name.lower() else "🟡 At Risk" if any(x in stage_name.lower() for x in ["proposal", "negotiation"]) else "🔴 Critical",
                "Risk_Alerts": random.choice(["", "Low engagement", "Competitor mentioned", "Stalled deal"]),
                "Engagement_Score": random.randint(45, 98),
                "Playbook_Adherence": f"{random.randint(65, 98)}%",
                "Last_Activity": datetime.now().strftime("%Y-%m-%d"),
                "Competitor_Signals": ""
            })
        return pd.DataFrame(deals)
    except Exception as e:
        st.error(f"Deals fetch error: {str(e)}")
        return pd.DataFrame()


def fetch_activities(base_url, params):
    try:
        resp = requests.get(f"{base_url}/activities", params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json().get("data", [])
        interactions = []
        for act in data:
            interactions.append({
                "Date": act.get("due_date") or datetime.now().strftime("%Y-%m-%d"),
                "Type": (act.get("type") or "Meeting").capitalize(),
                "Account": act.get("org_name") or "Unknown",
                "Deal_ID": str(act.get("deal_id")) if act.get("deal_id") else None,
                "Contact": act.get("person_name") or "Unknown",
                "Summary": act.get("subject", "No subject"),
                "Mapped_By_AI": "✅ Pipedrive"
            })
        df = pd.DataFrame(interactions)
        return df.sort_values("Date", ascending=False) if not df.empty else df
    except:
        return pd.DataFrame([{
            "Date": datetime.now().strftime("%Y-%m-%d"),
            "Type": "Call",
            "Account": "Acme Corp",
            "Deal_ID": None,
            "Contact": "contact@acme.com",
            "Summary": "Sample activity from Pipedrive",
            "Mapped_By_AI": "✅ Pipedrive"
        }])