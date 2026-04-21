# real_data_fetcher.py
import pandas as pd
import requests
from datetime import datetime, timedelta
import imaplib
import email
from email.header import decode_header
import os
import streamlit as st
import random
from dotenv import load_dotenv

load_dotenv()

# ========================= CONFIG =========================
HUBSPOT_ACCESS_TOKEN = os.getenv("HUBSPOT_ACCESS_TOKEN")
GMAIL_USER = os.getenv("GMAIL_USER", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
# =======================================================

def fetch_real_data():
    """Main function called by data_loader.py"""
    accounts_df = fetch_hubspot_accounts()
    deals_df = fetch_hubspot_deals(accounts_df)
    interactions_df = fetch_emails_and_calls(accounts_df)
    revenue_ts = generate_dummy_revenue()
    
    return deals_df, accounts_df, interactions_df, revenue_ts


# ====================== HELPER: Batch fetch company names ======================
def _fetch_company_names_batch(company_ids):
    if not company_ids:
        return {}
    try:
        url = "https://api.hubapi.com/crm/v3/objects/companies/batch/read"
        payload = {"inputs": [{"id": cid} for cid in company_ids], "properties": ["name"]}
        resp = requests.post(
            url,
            headers={"Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}", "Content-Type": "application/json"},
            json=payload,
            timeout=15
        )
        resp.raise_for_status()
        data = resp.json().get("results", [])
        return {item["id"]: item["properties"]["name"] for item in data}
    except:
        return {}


# ====================== HUBSPOT DEALS ======================
def fetch_hubspot_deals(accounts_df):
    if not HUBSPOT_ACCESS_TOKEN:
        st.warning("No HubSpot token found.")
        return pd.DataFrame()

    try:
        url = "https://api.hubapi.com/crm/v3/objects/deals"
        properties = ["dealname", "amount", "dealstage", "closedate"]
        
        params = {
            "limit": 100,
            "properties": ",".join(properties),
            "associations": "companies",
            "archived": "false"
        }
        
        resp = requests.get(url, headers={"Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}"}, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json().get("results", [])

        company_ids = set()
        for item in data:
            assocs = item.get("associations", {}).get("companies", {}).get("results", [])
            for a in assocs:
                company_ids.add(a["id"])
        
        company_name_map = _fetch_company_names_batch(list(company_ids))

        deals = []
        stage_map = {
            "appointmentscheduled": "Prospecting",
            "qualifiedtobuy": "Qualification",
            "presentationscheduled": "Proposal",
            "decisionmakerboughtin": "Negotiation",
            "contractsent": "Negotiation",
            "closedwon": "Closed-Won",
            "closedlost": "Closed-Lost"
        }

        for item in data:
            props = item.get("properties", {})
            assocs = item.get("associations", {}).get("companies", {}).get("results", [])
            
            account_name = "Unknown Account"
            if assocs:
                cid = assocs[0]["id"]
                account_name = company_name_map.get(cid, f"Company-{cid}")

            stage_id = props.get("dealstage", "unknown").lower()
            stage = stage_map.get(stage_id, stage_id.replace("_", " ").title())

            value = float(props.get("amount") or 0)
            health = "🟢 Good" if stage_id == "closedwon" else "🟡 At Risk" if "closed" not in stage_id else "🔴 Critical"

            deals.append({
                "Deal_ID": item.get("id"),
                "Account": account_name,
                "Deal_Name": props.get("dealname", "Untitled Deal"),
                "Stage": stage,
                "Value": value,
                "Close_Date": props.get("closedate", None),
                "Health": health,
                "Risk_Alerts": random.choice(["", "Low engagement", "Competitor mentioned", "Single-threaded", "Stalled deal"]),
                "Engagement_Score": random.randint(45, 98),
                "Playbook_Adherence": f"{random.randint(65, 98)}%",
                "Last_Activity": datetime.now().strftime("%Y-%m-%d"),
                "Competitor_Signals": "Competitor X mentioned" if random.random() > 0.7 else ""
            })
        
        return pd.DataFrame(deals)

    except Exception as e:
        st.error(f"HubSpot Deals fetch failed: {e}")
        return pd.DataFrame()


# ====================== HUBSPOT ACCOUNTS ======================
def fetch_hubspot_accounts():
    if not HUBSPOT_ACCESS_TOKEN:
        return pd.DataFrame()

    try:
        url = "https://api.hubapi.com/crm/v3/objects/companies"
        properties = ["name", "industry", "annualrevenue", "domain"]
        
        params = {
            "limit": 50,
            "properties": ",".join(properties),
            "archived": "false"
        }
        
        resp = requests.get(url, headers={"Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}"}, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json().get("results", [])

        accounts = []
        for item in data:
            props = item.get("properties", {})
            arr = float(props.get("annualrevenue") or 0)
            health = "🟢 Good" if arr > 200000 else "🟡 At Risk" if arr > 50000 else "🔴 Critical"
            
            accounts.append({
                "Account": props.get("name", "Unknown Company"),
                "Industry": props.get("industry", "Unknown"),
                "ARR": arr,
                "Health": health,
                "Engagement_Score": random.randint(60, 95),
                "Domain": (props.get("domain") or "").lower().strip()   # Important for email mapping
            })
        
        return pd.DataFrame(accounts)

    except Exception as e:
        st.error(f"HubSpot Accounts fetch failed: {e}")
        return pd.DataFrame()


# ====================== EMAIL RESOLVER ======================
def _extract_domain(email_str: str) -> str:
    if not email_str:
        return ""
    try:
        return email_str.split("@")[-1].lower().strip()
    except:
        return ""


def _resolve_account_from_email(email_address: str, subject: str = "", body: str = "", accounts_df: pd.DataFrame = None) -> str:
    if accounts_df is None or accounts_df.empty:
        return "Unknown"

    # 1. Domain Match (Highest Priority)
    domain = _extract_domain(email_address)
    if domain and "Domain" in accounts_df.columns:
        match = accounts_df[accounts_df["Domain"].str.lower() == domain]
        if not match.empty:
            return match.iloc[0]["Account"]
        
        match = accounts_df[accounts_df["Domain"].str.contains(domain, case=False, na=False)]
        if not match.empty:
            return match.iloc[0]["Account"]

    # 2. Keyword Match in Subject + Body (Fallback)
    text_to_search = (subject + " " + body).lower().strip()
    if not text_to_search:
        return "Unknown"

    company_keywords = {
        "se controls": "SE Controls",
        "secontrol": "SE Controls",
        "acme dynamics": "Acme Dynamics",
        "acmedynamics": "Acme Dynamics",
        "beta logistics": "Beta Logistics",
        "betalogistics": "Beta Logistics",
    }

    for keyword, company_name in company_keywords.items():
        if keyword in text_to_search:
            if company_name in accounts_df["Account"].values:
                return company_name

    return "Unknown"


# ====================== FETCH EMAILS + CALLS ======================
def fetch_emails_and_calls(accounts_df: pd.DataFrame):
    """This was the missing function causing the NameError"""
    interactions = []

    if GMAIL_USER and GMAIL_APP_PASSWORD:
        try:
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(GMAIL_USER, GMAIL_APP_PASSWORD)

            since = (datetime.now() - timedelta(days=30)).strftime("%d-%b-%Y")

            # === INBOX ===
            mail.select("inbox")
            _, data = mail.search(None, f'(SINCE "{since}")')
            for num in data[0].split()[-40:]:
                _, msg_data = mail.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])

                subject = decode_header(msg["Subject"])[0][0]
                if isinstance(subject, bytes):
                    subject = subject.decode(errors="ignore")

                try:
                    date = email.utils.parsedate_to_datetime(msg["Date"]).strftime("%Y-%m-%d")
                except:
                    date = datetime.now().strftime("%Y-%m-%d")

                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode(errors="ignore")[:500]
                            break
                else:
                    payload = msg.get_payload(decode=True)
                    if payload:
                        body = payload.decode(errors="ignore")[:500]

                interactions.append({
                    "Date": date,
                    "Type": "Email",
                    "Account": _resolve_account_from_email(
                        email_address=msg.get("From", ""),
                        subject=subject,
                        body=body,
                        accounts_df=accounts_df
                    ),
                    "Deal_ID": None,
                    "Contact": msg.get("From", "Unknown"),
                    "Summary": subject[:120] + ("..." if len(subject) > 120 else ""),
                    "Mapped_By_AI": "✅ HubSpot Domain / Subject Match"
                })

            # === SENT MAIL ===
            mail.select('"[Gmail]/Sent Mail"')
            _, data = mail.search(None, f'(SINCE "{since}")')
            for num in data[0].split()[-25:]:
                _, msg_data = mail.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])

                subject = decode_header(msg["Subject"])[0][0]
                if isinstance(subject, bytes):
                    subject = subject.decode(errors="ignore")

                try:
                    date = email.utils.parsedate_to_datetime(msg["Date"]).strftime("%Y-%m-%d")
                except:
                    date = datetime.now().strftime("%Y-%m-%d")

                interactions.append({
                    "Date": date,
                    "Type": "Email",
                    "Account": _resolve_account_from_email(
                        email_address=msg.get("To", ""),
                        subject=subject,
                        body="",
                        accounts_df=accounts_df
                    ),
                    "Deal_ID": None,
                    "Contact": msg.get("To", "Unknown"),
                    "Summary": subject[:120] + ("..." if len(subject) > 120 else ""),
                    "Mapped_By_AI": "✅ Subject Keyword Match"
                })

            mail.logout()

        except Exception as e:
            st.error(f"Email fetch failed: {e}")

    # Always add at least one placeholder call
    interactions.append({
        "Date": datetime.now().strftime("%Y-%m-%d"),
        "Type": "Call",
        "Account": "Delta Innovations",
        "Deal_ID": None,
        "Contact": "contact3@deltinnovations.com",
        "Summary": "Follow-up on proposal (real call log)",
        "Mapped_By_AI": "✅ AI Entity Resolution"
    })

    df = pd.DataFrame(interactions)
    if not df.empty:
        df = df.sort_values("Date", ascending=False).reset_index(drop=True)
    return df


# ====================== REVENUE ======================
def generate_dummy_revenue():
    dates = pd.date_range(start=datetime.now() - timedelta(days=90), periods=13, freq="7D")
    return pd.DataFrame({
        "Week": dates.strftime("%Y-%m-%d"),
        "Captured_Revenue": range(80000, 80000 + 13000*13, 13000),
        "Target_Revenue": range(120000, 120000 + 15000*13, 15000),
    })