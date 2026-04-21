# data_sources/google_calendar_fetcher.py
import pandas as pd
from datetime import datetime, timedelta
import re
from typing import Dict, List, Any, Optional

class GoogleCalendarFetcher:
    """
    Google Calendar integration for meeting data extraction
    Note: This is a mock implementation for demonstration
    Replace with actual Google Calendar API integration
    """
    
    def __init__(self, credentials_json: Optional[str] = None):
        self.credentials = credentials_json
        self.mock_data = self._generate_mock_meeting_data()
    
    def _generate_mock_meeting_data(self) -> List[Dict]:
        """Generate mock meeting data for demonstration"""
        companies = ["Acme Corp", "Beta Dynamics", "Gamma Solutions", "Delta Innovations", "Epsilon Retail"]
        meetings = []
        
        for i, company in enumerate(companies):
            # Generate 2-3 meetings per company
            for j in range(2):
                meeting_date = datetime.now() - timedelta(days=i*3 + j)
                
                meetings.append({
                    "meeting_id": f"meet_{company.lower().replace(' ', '_')}_{j+1}",
                    "title": f"{company} - {'Product Demo' if j == 0 else 'Follow-up Meeting'}",
                    "start_time": meeting_date.isoformat(),
                    "end_time": (meeting_date + timedelta(hours=1)).isoformat(),
                    "attendees": [
                        {
                            "email": f"contact{j+1}@{company.lower().replace(' ', '')}.com",
                            "name": f"Contact {j+1} from {company}",
                            "is_organizer": False,
                            "response_status": "accepted"
                        },
                        {
                            "email": "sales.rep@yourcompany.com",
                            "name": "Sales Representative",
                            "is_organizer": True,
                            "response_status": "accepted"
                        }
                    ],
                    "meeting_link": f"https://meet.google.com/abc-defg-h{i}{j}",
                    "description": f"Discussion with {company} about their requirements",
                    "company_name": company
                })
        
        return meetings
    
    def get_company_meetings(self, company_name: str, days_back: int = 30, days_forward: int = 30) -> List[Dict]:
        """Get all meetings for a specific company"""
        company_meetings = []
        
        for meeting in self.mock_data:
            if meeting["company_name"] == company_name:
                company_meetings.append(meeting)
        
        return company_meetings
    
    def get_all_meetings(self, days_back: int = 30, days_forward: int = 30) -> List[Dict]:
        """Get all meetings from calendar"""
        return self.mock_data
    
    def extract_company_from_event(self, event: Dict) -> Optional[str]:
        """Extract company name from meeting event"""
        # Try to extract company from title or description
        title = event.get("title", "")
        description = event.get("description", "")
        
        # Look for company names in title/description
        companies = ["Acme Corp", "Beta Dynamics", "Gamma Solutions", "Delta Innovations", "Epsilon Retail"]
        
        for company in companies:
            if company.lower() in title.lower() or company.lower() in description.lower():
                return company
        
        return None
    
    def _calculate_duration(self, meeting_data: Dict) -> int:
        """Calculate meeting duration in minutes"""
        try:
            start = datetime.fromisoformat(meeting_data["start_time"])
            end = datetime.fromisoformat(meeting_data["end_time"])
            return int((end - start).total_seconds() / 60)
        except:
            return 60  # Default 1 hour
    
    def _classify_meeting_type(self, meeting_data: Dict) -> str:
        """Classify meeting type based on title and description"""
        title = meeting_data.get("title", "").lower()
        description = meeting_data.get("description", "").lower()
        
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
        # Simple logic: if email domain matches company name, it's customer
        company_domain = company_name.lower().replace(" ", "").replace("corp", "").replace("dynamics", "").replace("solutions", "").replace("innovations", "").replace("retail", "")
        return company_domain in email.lower() or "yourcompany.com" not in email.lower()

def sync_calendar_to_company_db(company_db, days_back: int = 30, days_forward: int = 30):
    """
    Sync calendar meetings to company database
    """
    calendar_fetcher = GoogleCalendarFetcher()
    meetings = calendar_fetcher.get_all_meetings(days_back, days_forward)
    
    meetings_synced = 0
    communications_synced = 0
    for meeting in meetings:
        company_name = meeting.get("company_name")
        if company_name:
            # Process meeting attendees
            customer_attendees = []
            our_representatives = []
            
            for attendee in meeting.get("attendees", []):
                if calendar_fetcher._is_customer_email(attendee["email"], company_name):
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

            # Also persist communication event for timeline/history analytics
            if hasattr(company_db, 'add_communication'):
                all_attendees = meeting.get("attendees", [])
                company_db.add_communication(
                    company_name,
                    {
                        "communication_id": f"CAL-{meeting['meeting_id']}",
                        "channel": "Google Meet",
                        "direction": "outbound",
                        "timestamp": meeting["start_time"],
                        "subject": meeting["title"],
                        "summary": meeting.get("description", ""),
                        "attendees": all_attendees,
                        "source": "google_calendar",
                        "metadata": {
                            "meeting_link": meeting.get("meeting_link", ""),
                            "meeting_type": calendar_fetcher._classify_meeting_type(meeting),
                        },
                    },
                )
                communications_synced += 1

    result = {
        "meetings_synced": meetings_synced,
        "communications_synced": communications_synced
    }
    if hasattr(company_db, "update_sync_status"):
        company_db.update_sync_status("google_calendar", "success", result)
    return result
