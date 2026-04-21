# company_database.py
import json
import random
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any
import pandas as pd


class CompanyDatabase:
    """
    Company-centric database system for organizing sales data by company
    Supports:
    - Deals
    - Interactions
    - Communications
    - Meetings (manual + Google Meet real-time ingestion)
    """

    def __init__(self):
        self.companies = {}
        self.db_path = "company_data.db"

        self._init_sqlite()
        self._initialize_with_sample_data()
        self._load_persisted_records()

    # =========================
    # DB INIT
    # =========================
    def _init_sqlite(self):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()

            cur.execute("""
                CREATE TABLE IF NOT EXISTS meetings (
                    meeting_id TEXT PRIMARY KEY,
                    company_name TEXT,
                    title TEXT,
                    date TEXT,
                    duration INTEGER,
                    meeting_link TEXT,
                    description TEXT,
                    customer_attendees TEXT,
                    our_representatives TEXT,
                    meeting_type TEXT,
                    outcome TEXT,
                    action_items TEXT,
                    created_at TEXT
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS communications (
                    communication_id TEXT PRIMARY KEY,
                    company_name TEXT,
                    channel TEXT,
                    direction TEXT,
                    timestamp TEXT,
                    subject TEXT,
                    summary TEXT,
                    attendees TEXT,
                    source TEXT,
                    metadata TEXT,
                    created_at TEXT
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS sync_status (
                    source TEXT PRIMARY KEY,
                    last_synced_at TEXT,
                    status TEXT,
                    details TEXT
                )
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS interactions (
                    interaction_id TEXT PRIMARY KEY,
                    company_name TEXT,
                    date TEXT,
                    type TEXT,
                    summary TEXT,
                    duration INTEGER,
                    content TEXT,
                    created_at TEXT
                )
            """)

            conn.commit()

    # =========================
    # LOAD PERSISTED DATA
    # =========================
    def _load_persisted_records(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()

            # Meetings
            cur.execute("SELECT * FROM meetings ORDER BY date DESC")
            for row in cur.fetchall():
                company = row["company_name"]
                self.create_company_record(company)

                meeting = {
                    "meeting_id": row["meeting_id"],
                    "title": row["title"],
                    "date": row["date"],
                    "duration": row["duration"],
                    "meeting_link": row["meeting_link"],
                    "description": row["description"],
                    "customer_attendees": json.loads(row["customer_attendees"] or "[]"),
                    "our_representatives": json.loads(row["our_representatives"] or "[]"),
                    "meeting_type": row["meeting_type"],
                    "outcome": row["outcome"],
                    "action_items": json.loads(row["action_items"] or "[]"),
                    "created_at": row["created_at"]
                }

                self._upsert_meeting_memory(company, meeting)

            # Communications
            cur.execute("SELECT * FROM communications ORDER BY timestamp DESC")
            for row in cur.fetchall():
                company = row["company_name"]
                self.create_company_record(company)

                comm = {
                    "communication_id": row["communication_id"],
                    "channel": row["channel"],
                    "direction": row["direction"],
                    "timestamp": row["timestamp"],
                    "subject": row["subject"],
                    "summary": row["summary"],
                    "attendees": json.loads(row["attendees"] or "[]"),
                    "source": row["source"],
                    "metadata": json.loads(row["metadata"] or "{}"),
                    "created_at": row["created_at"]
                }

                self._upsert_communication_memory(company, comm)

            # Interactions
            cur.execute("SELECT * FROM interactions ORDER BY date DESC")
            for row in cur.fetchall():
                company = row["company_name"]
                self.create_company_record(company)

                interaction = {
                    "interaction_id": row["interaction_id"],
                    "Date": row["date"],
                    "Type": row["type"],
                    "Account": row["company_name"],
                    "Summary": row["summary"],
                    "Duration": row["duration"],
                    "Content": row["content"],
                    "created_at": row["created_at"]
                }
                
                interactions = self.companies[company].setdefault("interactions", [])
                interactions.append(interaction)

    # =========================
    # COMPANY INIT
    # =========================
    def _initialize_with_sample_data(self):
        sample_companies = [
            "Acme Corp", "Beta Dynamics", "Gamma Solutions",
            "Delta Innovations", "Epsilon Retail", "Zeta Logistics",
            "Eta Energy", "Theta Pharma"
        ]

        for c in sample_companies:
            self.create_company_record(c)

    def create_company_record(self, company_name: str):
        if company_name in self.companies:
            return

        self.companies[company_name] = {
            "company_info": {
                "name": company_name,
                "created_at": datetime.now().isoformat(),
                "industry": "Technology",
                "arr": random.randint(100000, 500000),
                "domain": f"{company_name.lower().replace(' ', '')}.com",
                "health": "Good"
            },
            "deals": [],
            "interactions": [],
            "communications": [],
            "meetings": [],
            "contacts": []
        }

        self._add_sample_deals(company_name)
        self._add_sample_interactions(company_name)

    # =========================
    # SAMPLE DATA
    # =========================
    def _add_sample_deals(self, company_name):
        stages = ["Prospecting", "Qualification", "Proposal", "Negotiation", "Closed-Won"]

        for i in range(random.randint(1, 3)):
            self.companies[company_name]["deals"].append({
                "Deal_ID": f"DEAL-{company_name[:3]}-{i}",
                "Account": company_name,
                "Stage": random.choice(stages),
                "Value": random.randint(10000, 200000),
                "Engagement_Score": random.randint(40, 95)
            })

    def _add_sample_interactions(self, company_name):
        for i in range(random.randint(3, 6)):
            self.companies[company_name]["interactions"].append({
                "Date": (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d"),
                "Type": random.choice(["Call", "Email", "Meeting"]),
                "Account": company_name,
                "Summary": "Sample interaction"
            })

    # =========================
    # 🔥 REAL-TIME MEETING INGESTION (IMPORTANT)
    # =========================
    def add_meeting_from_calendar_event(self, company_name: str, event: Dict):
        """
        REAL TIME Google Calendar / Meet ingestion
        """

        self.create_company_record(company_name)

        meeting = {
            "meeting_id": event.get("id", f"MEET-{datetime.now().timestamp()}"),
            "title": event.get("summary", "Google Meet"),
            "date": event.get("start", {}).get("dateTime", datetime.now().isoformat()),
            "duration": self._calculate_duration(event),
            "meeting_link": event.get("hangoutLink", ""),
            "description": event.get("description", ""),
            "customer_attendees": self._parse_attendees(event),
            "our_representatives": [],
            "meeting_type": "Google Meet",
            "outcome": "",
            "action_items": [],
            "created_at": datetime.now().isoformat()
        }

        self._upsert_meeting_memory(company_name, meeting)
        self._persist_meeting(company_name, meeting)

        return meeting

    # =========================
    # MANUAL MEETING
    # =========================
    def add_meeting(self, company_name: str, meeting_data: Dict):
        self.create_company_record(company_name)

        meeting = {
            "meeting_id": meeting_data.get("meeting_id", f"MEET-{datetime.now().timestamp()}"),
            "title": meeting_data.get("title", "Meeting"),
            "date": meeting_data.get("date", datetime.now().isoformat()),
            "duration": meeting_data.get("duration", 60),
            "meeting_link": meeting_data.get("meeting_link", ""),
            "description": meeting_data.get("description", ""),
            "customer_attendees": meeting_data.get("customer_attendees", []),
            "our_representatives": meeting_data.get("our_representatives", []),
            "meeting_type": meeting_data.get("meeting_type", "Manual"),
            "outcome": meeting_data.get("outcome", ""),
            "action_items": meeting_data.get("action_items", []),
            "created_at": datetime.now().isoformat()
        }

        self._upsert_meeting_memory(company_name, meeting)
        self._persist_meeting(company_name, meeting)

        return meeting

    # =========================
    # INTERACTIONS
    # =========================
    def add_interaction(self, interaction_data: Dict):
        company_name = interaction_data.get("Account")
        if not company_name:
            return
        
        self.create_company_record(company_name)
        
        if "interaction_id" not in interaction_data:
            interaction_data["interaction_id"] = f"INT-{datetime.now().timestamp()}"
            
        interactions = self.companies[company_name].setdefault("interactions", [])
        interactions.append(interaction_data)
        
        # Persist interaction
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT OR REPLACE INTO interactions VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                interaction_data["interaction_id"],
                company_name,
                interaction_data.get("Date", datetime.now().strftime("%Y-%m-%d")),
                interaction_data.get("Type", "Meeting"),
                interaction_data.get("Summary", ""),
                interaction_data.get("Duration", 0),
                interaction_data.get("Content", ""),
                datetime.now().isoformat()
            ))
            conn.commit()
        return interaction_data

    # =========================
    # HELPERS
    # =========================
    def _calculate_duration(self, event):
        try:
            start = event["start"]["dateTime"]
            end = event["end"]["dateTime"]
            s = datetime.fromisoformat(start.replace("Z", "+00:00"))
            e = datetime.fromisoformat(end.replace("Z", "+00:00"))
            return int((e - s).total_seconds() / 60)
        except:
            return 60

    def _parse_attendees(self, event):
        return [
            {
                "email": a.get("email"),
                "name": a.get("email", "").split("@")[0]
            }
            for a in event.get("attendees", [])
        ]

    # =========================
    # MEMORY UPSERT
    # =========================
    def _upsert_meeting_memory(self, company, meeting):
        meetings = self.companies[company].setdefault("meetings", [])

        for i, m in enumerate(meetings):
            if m["meeting_id"] == meeting["meeting_id"]:
                meetings[i] = meeting
                return

        meetings.append(meeting)

    def _upsert_communication_memory(self, company, comm):
        comms = self.companies[company].setdefault("communications", [])
        comms.append(comm)

    # =========================
    # SQLITE PERSIST
    # =========================
    def _persist_meeting(self, company, m):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT OR REPLACE INTO meetings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                m["meeting_id"], company, m["title"], m["date"], m["duration"],
                m["meeting_link"], m["description"],
                json.dumps(m["customer_attendees"]),
                json.dumps(m["our_representatives"]),
                m["meeting_type"], m["outcome"],
                json.dumps(m["action_items"]),
                m["created_at"]
            ))
            conn.commit()

    # =========================
    # PUBLIC API
    # =========================
    def get_all_companies(self):
        return list(self.companies.keys())

    def get_company_data(self, company):
        return self.companies.get(company, {})

    def get_company_summary(self, company):
        data = self.companies.get(company, {})
        deals = data.get("deals", [])
        health_score = int(sum(d.get("Engagement_Score", 85) for d in deals) / len(deals)) if deals else 85
        return {
            "name": company,
            "company_info": data.get("company_info", {"name": company}),
            "pipeline_value": sum(d.get("Value", 0) for d in deals),
            "active_deals": len(deals),
            "total_interactions": len(data.get("interactions", [])),
            "total_meetings": len(data.get("meetings", [])),
            "total_communications": len(data.get("communications", [])),
            "health_score": health_score,
            "key_contacts": data.get("contacts", []),
            "latest_activity": {"type": "none"}
        }

    def get_company_timeline(self, company_name: str):
        company_data = self.get_company_data(company_name)
        timeline = []

        for m in company_data.get("meetings", []):
            timeline.append({
                "type": "meeting",
                "title": m.get("title", "Meeting"),
                "timestamp": m.get("date", ""),
                "summary": m.get("description", ""),
                "meta": {"duration": m.get("duration", 0), "outcome": m.get("outcome", "")}
            })

        for i in company_data.get("interactions", []):
            timeline.append({
                "type": "interaction",
                "title": i.get("Type", "Interaction"),
                "timestamp": i.get("Date", ""),
                "summary": i.get("Summary", ""),
                "meta": {"content": i.get("Content", "")}
            })

        for c in company_data.get("communications", []):
            timeline.append({
                "type": "communication",
                "title": c.get("channel", "Communication").title(),
                "timestamp": c.get("timestamp", ""),
                "summary": c.get("summary", ""),
                "meta": {"subject": c.get("subject", "")}
            })

        timeline.sort(key=lambda x: x["timestamp"], reverse=True)
        return timeline

    def update_meeting_notes(self, company_name, meeting_id, outcome, action_items):
        company_data = self.get_company_data(company_name)
        for m in company_data.get("meetings", []):
            if m.get("meeting_id") == meeting_id:
                m["outcome"] = outcome
                m["action_items"] = action_items
                self._persist_meeting(company_name, m)
                return True
        return False

    def reassign_communication_company(self, comm_id, new_company):
        target_comm = None
        for c_name, c_data in self.companies.items():
            comms = c_data.get("communications", [])
            for i, comm in enumerate(comms):
                if comm.get("communication_id") == comm_id:
                    target_comm = comms.pop(i)
                    break
            if target_comm:
                break
                
        if not target_comm:
            return False
            
        self.create_company_record(new_company)
        self.companies[new_company].setdefault("communications", []).append(target_comm)
        
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("UPDATE communications SET company_name = ? WHERE communication_id = ?", (new_company, comm_id))
            conn.commit()
            
        return True

# GLOBAL INSTANCE
company_db = CompanyDatabase()