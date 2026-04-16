# data_generator.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_synthetic_data():
    np.random.seed(42)
    random.seed(42)
    
    # Accounts
    accounts = [
        {"Account": "Acme Corp", "Industry": "Manufacturing", "ARR": 245000, "Health": "🟢 Good", "Engagement_Score": 92},
        {"Account": "Beta Dynamics", "Industry": "Tech", "ARR": 180000, "Health": "🟡 At Risk", "Engagement_Score": 65},
        {"Account": "Gamma Solutions", "Industry": "Healthcare", "ARR": 320000, "Health": "🟢 Good", "Engagement_Score": 88},
        {"Account": "Delta Innovations", "Industry": "Finance", "ARR": 95000, "Health": "🔴 Critical", "Engagement_Score": 41},
        {"Account": "Epsilon Retail", "Industry": "Retail", "ARR": 410000, "Health": "🟢 Good", "Engagement_Score": 95},
        {"Account": "Zeta Logistics", "Industry": "Logistics", "ARR": 135000, "Health": "🟡 At Risk", "Engagement_Score": 73},
        {"Account": "Eta Energy", "Industry": "Energy", "ARR": 275000, "Health": "🟢 Good", "Engagement_Score": 84},
        {"Account": "Theta Pharma", "Industry": "Pharma", "ARR": 520000, "Health": "🟢 Good", "Engagement_Score": 90},
    ]
    accounts_df = pd.DataFrame(accounts)

    # Deals
    deals_data = []
    stages = ["Prospecting", "Qualification", "Proposal", "Negotiation", "Closed-Won", "Closed-Lost"]
    risk_options = ["Stalled deal", "Low engagement", "Single-threaded", "Competitor mentioned", "No recent activity"]

    for i in range(18):
        account = random.choice(accounts_df["Account"].tolist())
        stage = random.choice(stages)
        value = random.randint(15, 450) * 1000
        close_date = datetime.now() + timedelta(days=random.randint(-30, 120))
        risks = random.sample(risk_options, k=random.randint(1, 3))
        
        deals_data.append({
            "Deal_ID": f"DEAL-{1000+i}",
            "Account": account,
            "Deal_Name": f"{account} - Q2 Expansion",
            "Stage": stage,
            "Value": value,
            "Close_Date": close_date.strftime("%Y-%m-%d"),
            "Health": f"{'🟢' if stage in ['Closed-Won','Negotiation'] else '🟡' if stage in ['Proposal','Qualification'] else '🔴'} {stage}",
            "Risk_Alerts": ", ".join(risks),
            "Engagement_Score": random.randint(30, 98),
            "Playbook_Adherence": f"{random.randint(65, 98)}%",
            "Last_Activity": (datetime.now() - timedelta(days=random.randint(0, 15))).strftime("%Y-%m-%d"),
            "Competitor_Signals": "Competitor X mentioned" if "Competitor mentioned" in risks else ""
        })
    
    deals_df = pd.DataFrame(deals_data)

    # Interactions (Call + Email Logs)
    interaction_types = ["Call", "Email", "Meeting", "SMS"]
    interactions = []
    for i in range(45):
        account = random.choice(accounts_df["Account"].tolist())
        deal_row = deals_df[deals_df["Account"] == account]
        deal_id = random.choice(deal_row["Deal_ID"].tolist()) if not deal_row.empty and random.random() > 0.3 else None
        
        interactions.append({
            "Date": (datetime.now() - timedelta(days=random.randint(0, 40))).strftime("%Y-%m-%d"),
            "Type": random.choice(interaction_types),
            "Account": account,
            "Deal_ID": deal_id,
            "Contact": f"contact{random.randint(1,5)}@{account.lower().replace(' ', '')}.com",
            "Summary": random.choice([
                "Discussed pricing for expansion",
                "Follow-up on proposal",
                "Positive demo feedback",
                "Stakeholder mentioned competitor",
                "No reply - low engagement flagged"
            ]),
            "Mapped_By_AI": "✅ AI Entity Resolution"
        })
    
    interactions_df = pd.DataFrame(interactions).sort_values("Date", ascending=False)

    # Revenue Time Series
    dates = pd.date_range(start=datetime.now() - timedelta(days=90), periods=13, freq="7D")
    revenue_ts = pd.DataFrame({
        "Week": dates.strftime("%Y-%m-%d"),
        "Captured_Revenue": np.cumsum(np.random.randint(8000, 45000, len(dates))),
        "Target_Revenue": np.cumsum(np.random.randint(12000, 55000, len(dates))),
    })

    return deals_df, accounts_df, interactions_df, revenue_ts