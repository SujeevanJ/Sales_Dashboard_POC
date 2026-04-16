# populate_hubspot_sample_data.py
import requests
import os
from datetime import datetime

# ========================= CONFIG =========================
HUBSPOT_ACCESS_TOKEN = os.getenv("HUBSPOT_ACCESS_TOKEN")

headers = {
    "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
    "Content-Type": "application/json"
}
# =========================================================

def create_company(name, domain, industry="Manufacturing", annualrevenue=250000):
    url = "https://api.hubapi.com/crm/v3/objects/companies"
    payload = {
        "properties": {
            "name": name,
            "domain": domain,
            "industry": industry,
            "annualrevenue": str(annualrevenue)
        }
    }
    resp = requests.post(url, headers=headers, json=payload)
    if resp.status_code in (200, 201):
        company_id = resp.json()["id"]
        print(f"✅ Created Company: {name} (ID: {company_id})")
        return company_id
    else:
        print(f"❌ Failed to create {name}: {resp.status_code} - {resp.text}")
        return None


def create_deal(deal_name, amount, stage_id, close_date, company_id):
    url = "https://api.hubapi.com/crm/v3/objects/deals"
    
    payload = {
        "properties": {
            "dealname": deal_name,
            "amount": str(amount),
            "dealstage": stage_id,           # ← Using correct internal IDs
            "closedate": close_date
        },
        "associations": [
            {
                "to": {"id": company_id},
                "types": [{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 5}]
            }
        ]
    }
    
    resp = requests.post(url, headers=headers, json=payload)
    if resp.status_code in (200, 201):
        deal_id = resp.json()["id"]
        print(f"✅ Created Deal: {deal_name} | Amount: ${amount} | Stage: {stage_id} | Linked to Company ID: {company_id}")
        return deal_id
    else:
        print(f"❌ Failed to create deal {deal_name}: {resp.status_code} - {resp.text}")
        return None


def main():
    print("🚀 Starting HubSpot Sample Data Population (Fixed Version)...\n")
    
    # 1. Create 3 Companies
    companies = {}
    companies["SE Controls"] = create_company("SE Controls", "secontrols.com", "ACCOUNTING", 450000)
    companies["Acme Dynamics"] = create_company("Acme Dynamics", "acmedynamics.com", "AIRLINES_AVIATION", 320000)
    companies["Beta Logistics"] = create_company("Beta Logistics", "betalogistics.com", "LOGISTICS_AND_SUPPLY_CHAIN", 180000)
    
    company_list = [cid for cid in companies.values() if cid]
    if not company_list:
        print("❌ No companies created. Please check your HUBSPOT_ACCESS_TOKEN.")
        return
    
    # 2. Create 5 Deals with CORRECT stage IDs
    print("\n📋 Creating 5 sample deals...\n")
    
    deals_to_create = [
        ("Q2 Expansion Proposal", 125000, "presentationscheduled", "2026-06-15"),   # Proposal
        ("Enterprise Upgrade Deal", 85000,  "decisionmakerboughtin", "2026-05-30"), # Negotiation
        ("Initial Pilot Project", 45000,    "qualifiedtobuy", "2026-07-10"),        # Qualification
        ("Annual Renewal", 210000,          "closedwon", "2026-04-20"),             # Closed-Won
        ("New Implementation", 95000,       "appointmentscheduled", "2026-08-05"),  # Prospecting
    ]
    
    company_names = list(companies.keys())
    
    for i, (base_name, amount, stage_id, close_date) in enumerate(deals_to_create):
        company_id = company_list[i % len(company_list)]
        full_deal_name = f"{company_names[i % len(company_names)]} - {base_name}"
        
        create_deal(
            deal_name=full_deal_name,
            amount=amount,
            stage_id=stage_id,
            close_date=close_date,
            company_id=company_id
        )
    
    print("\n🎉 Sample data population completed!")
    print("✅ Now run your Streamlit dashboard and enable 'Use Real-Time Data'")
    print("Tip: Send test emails to secontrols.com, acmedynamics.com, or betalotistics.com to test mapping.")


if __name__ == "__main__":
    main()