# populate_pipedrive_sample_data.py
import requests
import random
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

# ========================= CONFIG =========================
API_TOKEN = os.getenv("PIPEDRIVE_API_TOKEN")
BASE_URL = "https://api.pipedrive.com/v1"
# =========================================================

headers = {"Content-Type": "application/json"}

def get_stages():
    """Fetch existing stages from your default pipeline"""
    url = f"{BASE_URL}/stages?api_token={API_TOKEN}"
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json().get("data", [])
        if data:
            stage_ids = [stage["id"] for stage in data]
            print(f"✅ Found {len(stage_ids)} stages. Using IDs: {stage_ids[:5]}...")
            return stage_ids
        else:
            print("⚠️ No stages found. Using fallback stage IDs.")
            return [1, 2, 3, 4, 5]
    except Exception as e:
        print(f"⚠️ Could not fetch stages: {e}. Using fallback.")
        return [1, 2, 3, 4, 5]


def create_organization(name):
    url = f"{BASE_URL}/organizations?api_token={API_TOKEN}"
    payload = {"name": name}
    resp = requests.post(url, json=payload, headers=headers, timeout=15)
    
    if resp.status_code in (200, 201):
        org_id = resp.json()["data"]["id"]
        print(f"✅ Created Organization: {name} (ID: {org_id})")
        return org_id
    else:
        print(f"❌ Failed to create {name}: {resp.status_code} - {resp.text}")
        return None


def create_deal(title, value, org_id, stage_id):
    url = f"{BASE_URL}/deals?api_token={API_TOKEN}"
    payload = {
        "title": title,
        "value": value,
        "org_id": org_id,
        "stage_id": stage_id,
        "expected_close_date": (datetime.now() + timedelta(days=random.randint(10, 120))).strftime("%Y-%m-%d")
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=15)
    
    if resp.status_code in (200, 201):
        print(f"✅ Created Deal: {title} | Value: ${value:,} | Stage ID: {stage_id}")
        return True
    else:
        print(f"❌ Failed deal '{title}': {resp.status_code} - {resp.text}")
        return False


def main():
    print("🚀 Populating sample data into Pipedrive...\n")
    
    if not API_TOKEN:
        print("❌ PIPEDRIVE_API_TOKEN not found in environment variables!")
        print("Please add it to your .env file:")
        print("PIPEDRIVE_API_TOKEN=your_actual_token_here")
        return

    # Step 1: Get real stage IDs from your account
    available_stages = get_stages()

    companies = ["Acme Corp", "Beta Dynamics", "Gamma Solutions", "Delta Innovations", "Epsilon Retail"]
    org_ids = []

    for name in companies:
        org_id = create_organization(name)
        if org_id:
            org_ids.append(org_id)

    if not org_ids:
        print("\n❌ No organizations created. Stopping.")
        return

    print("\n📋 Creating 8 sample deals...\n")
    for i in range(8):
        org_id = random.choice(org_ids)
        title = f"Q2 {random.choice(['Expansion', 'Renewal', 'Implementation', 'Upgrade'])} Deal #{i+1}"
        value = random.randint(25000, 350000)
        stage_id = random.choice(available_stages)
        create_deal(title, value, org_id, stage_id)

    print("\n🎉 Done! Check your Pipedrive account.")
    print("Now run your Streamlit app and select 'Pipedrive CRM' using the same API token.")


if __name__ == "__main__":
    main()