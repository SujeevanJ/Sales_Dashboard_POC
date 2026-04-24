# data_sources/google_calendar_fetcher.py
import os
import json
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

class GoogleCalendarFetcher:
    """
    Google Calendar integration for meeting data extraction using Service Account
    """
    
    def __init__(self, credentials_path: Optional[str] = None):
        if credentials_path is None:
            # Look for credentials.json in the same directory
            base_dir = os.path.dirname(os.path.abspath(__file__))
            credentials_path = os.path.join(base_dir, "credentials.json")
        
        self.credentials_path = credentials_path
        self.scopes = ["https://www.googleapis.com/auth/calendar.readonly"]
        self.calendar_id = "sujeevanj05@gmail.com" # Targeted user calendar
        
        try:
            self.creds = Credentials.from_service_account_file(
                self.credentials_path,
                scopes=self.scopes
            )
            self.service = build("calendar", "v3", credentials=self.creds)
        except Exception as e:
            print(f"Error initializing Google Calendar Service: {e}")
            self.service = None

    def get_all_meetings(self, days_back: int = 30, days_forward: int = 7) -> List[Dict]:
        """Get all meetings from the real Google Calendar API"""
        if not self.service:
            print("Google Calendar service not initialized.")
            return []

        now = datetime.utcnow()
        time_min = (now - timedelta(days=days_back)).isoformat() + 'Z'
        time_max = (now + timedelta(days=days_forward)).isoformat() + 'Z'

        try:
            events_result = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            events = events_result.get('items', [])
            
            processed_meetings = []
            for event in events:
                # Basic processing to match the app's expected format
                start = event.get('start', {}).get('dateTime', event.get('start', {}).get('date'))
                end = event.get('end', {}).get('dateTime', event.get('end', {}).get('date'))
                
                # Filter for meetings that likely involve external companies
                company_name = self.extract_company_from_event(event)
                
                processed_meetings.append({
                    "meeting_id": event.get("id"),
                    "title": event.get("summary", "No Title"),
                    "start_time": start,
                    "end_time": end,
                    "attendees": [
                        {
                            "email": a.get("email"),
                            "name": a.get("displayName", a.get("email", "").split("@")[0]),
                            "response_status": a.get("responseStatus")
                        }
                        for a in event.get("attendees", [])
                    ],
                    "meeting_link": event.get("hangoutLink", ""),
                    "description": event.get("description", ""),
                    "company_name": company_name
                })
            
            return processed_meetings
        except Exception as e:
            print(f"Error fetching events from Google Calendar: {e}")
            return []

    def extract_company_from_event(self, event: Dict) -> Optional[str]:
        """Extract company name from meeting event"""
        title = event.get("summary", "")
        description = event.get("description", "")
        
        # Priority 1: Check participants' email domains
        attendees = event.get("attendees", [])
        for a in attendees:
            email = a.get("email", "").lower()
            if "gmail.com" in email or "yourcompany.com" in email or "sujeevanj" in email:
                continue
            
            # Simple heuristic: extract domain part as company name
            if "@" in email:
                domain = email.split("@")[1].split(".")[0]
                # Map common domains to company names if needed
                mapping = {
                    "acme": "Acme Corp",
                    "betadynamics": "Beta Dynamics",
                    "gamma": "Gamma Solutions",
                    "deltainno": "Delta Innovations",
                    "epsilon": "Epsilon Retail"
                }
                if domain in mapping:
                    return mapping[domain]
        
        # Priority 2: Look for company names in title/description
        companies = ["Acme Corp", "Beta Dynamics", "Gamma Solutions", "Delta Innovations", "Epsilon Retail", "Acme", "Beta", "Gamma", "Delta", "Epsilon"]
        for company in companies:
            if company.lower() in title.lower() or company.lower() in description.lower():
                # Normalize
                if "Acme" in company: return "Acme Corp"
                if "Beta" in company: return "Beta Dynamics"
                if "Gamma" in company: return "Gamma Solutions"
                if "Delta" in company: return "Delta Innovations"
                if "Epsilon" in company: return "Epsilon Retail"
        
        return None

    def _calculate_duration(self, meeting_data: Dict) -> int:
        """Calculate meeting duration in minutes"""
        try:
            start = datetime.fromisoformat(meeting_data["start_time"].replace('Z', '+00:00'))
            end = datetime.fromisoformat(meeting_data["end_time"].replace('Z', '+00:00'))
            return int((end - start).total_seconds() / 60)
        except:
            return 60

    def _classify_meeting_type(self, meeting_data: Dict) -> str:
        """Classify meeting type based on title and description"""
        title = meeting_data.get("title", "").lower()
        description = (meeting_data.get("description") or "").lower()
        
        if "demo" in title or "demo" in description:
            return "Product Demo"
        elif "follow" in title or "follow" in description:
            return "Follow-up"
        elif "review" in title or "review" in description:
            return "Review"
        elif "proposal" in title or "proposal" in description:
            return "Proposal"
        else:
            return "General Meeting"

    def _is_customer_email(self, email: str, company_name: str) -> bool:
        """Determine if email belongs to customer"""
        if not email: return False
        # Normalize company name to search in domain
        company_token = company_name.lower().split(" ")[0]
        return company_token in email.lower() or ("gmail.com" not in email.lower() and "google.com" not in email.lower())

def sync_calendar_to_company_db(company_db, days_back: int = 30, days_forward: int = 7):
    """
    Sync real calendar meetings to company database
    """
    calendar_fetcher = GoogleCalendarFetcher()
    meetings = calendar_fetcher.get_all_meetings(days_back, days_forward)
    
    meetings_synced = 0
    communications_synced = 0
    
    for meeting in meetings:
        # Determine company - either detected by fetcher or default to 'Other'
        company_name = meeting.get("company_name")
        if not company_name:
            continue # Skip meetings not related to our target companies
            
        # Process meeting attendees
        customer_attendees = []
        our_representatives = []
        
        for attendee in meeting.get("attendees", []):
            if calendar_fetcher._is_customer_email(attendee.get("email"), company_name):
                customer_attendees.append(attendee)
            else:
                our_representatives.append(attendee)
        
        # Create meeting record
        meeting_record = {
            "meeting_id": meeting["meeting_id"],
            "title": meeting["title"],
            "date": meeting["start_time"],
            "duration": calendar_fetcher._calculate_duration(meeting),
            "meeting_link": meeting["meeting_link"],
            "description": meeting["description"],
            "customer_attendees": customer_attendees,
            "our_representatives": our_representatives,
            "meeting_type": calendar_fetcher._classify_meeting_type(meeting),
            "outcome": "",
            "action_items": [],
            "created_at": datetime.now().isoformat()
        }
        
        # Add to company database
        if hasattr(company_db, 'add_meeting'):
            company_db.add_meeting(company_name, meeting_record)
            meetings_synced += 1

        # Also persist interaction if applicable
        if hasattr(company_db, 'add_interaction'):
            interaction_data = {
                "Date": meeting["start_time"][:10],
                "Type": "Meeting",
                "Account": company_name,
                "Summary": meeting["title"],
                "Duration": meeting_record["duration"],
                "Content": meeting.get("description", ""),
                "Contact": customer_attendees[0].get("email") if customer_attendees else ""
            }
            company_db.add_interaction(interaction_data)
            communications_synced += 1

    result = {
        "meetings_synced": meetings_synced,
        "communications_synced": communications_synced
    }
    
    if hasattr(company_db, "update_sync_status"):
        company_db.update_sync_status("google_calendar", "success", result)
        
    return result
