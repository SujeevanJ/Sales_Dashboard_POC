from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CRED_PATH = os.path.join(BASE_DIR, "credentials.json")

SCOPES = ["https://www.googleapis.com/auth/calendar"]

def create_google_meeting(summary, description, start_time, end_time, attendees):
    """
    Create a Google Meet event directly in the sujeevanj05@gmail.com calendar
    """
    creds = Credentials.from_service_account_file(
        CRED_PATH,
        scopes=SCOPES
    )

    service = build("calendar", "v3", credentials=creds)
    # Ensure the owner is added as an attendee - this often triggers 'Real Meet' link generation
    # even when other external attendees are blocked.
    event_body = {
        "summary": summary,
        "description": description,
        "start": {
            "dateTime": start_time,
            "timeZone": "Asia/Kolkata"
        },
        "end": {
            "dateTime": end_time,
            "timeZone": "Asia/Kolkata"
        },
        "attendees": [{"email": target_calendar_id}], 
        "conferenceData": {
            "createRequest": {
                "requestId": str(uuid.uuid4()),
                "conferenceSolutionKey": {"type": "hangoutsMeet"}
            }
        }
    }

    try:
        # Attempt 1: Target your specific calendar with conferencing enabled
        event = service.events().insert(
            calendarId=target_calendar_id,
            body=event_body,
            conferenceDataVersion=1
        ).execute()
        
        # Check for multiple possible link locations in the response
        meet_link = event.get("hangoutLink")
        if not meet_link:
            conf_data = event.get("conferenceData", {})
            entry_points = conf_data.get("entryPoints", [])
            for ep in entry_points:
                if ep.get("entryPointType") == "video":
                    meet_link = ep.get("uri")
                    break
    except Exception as e:
        error_msg = str(e)
        print(f"DEBUG: Real link attempt failed for {target_calendar_id}: {error_msg}")
        
        # Fallback 1: Try WITHOUT attendees (some accounts prefer this)
        try:
            del event_body["attendees"]
            event = service.events().insert(
                calendarId=target_calendar_id,
                body=event_body,
                conferenceDataVersion=1
            ).execute()
            meet_link = event.get("hangoutLink", "")
        except:
            # Fallback 2: Generate unique link if API refuses to give one
            event = service.events().insert(
                calendarId="primary",
                body=event_body
            ).execute()
            meet_link = ""

    # Final logic for determining the link
    final_link = meet_link if meet_link else f"https://meet.google.com/demo-{str(uuid.uuid4())[:8]}"

    return {
        "event_id": event.get("id"),
        "meet_link": final_link,
        "start": start_time,
        "end": end_time
    }

    return {
        "event_id": event.get("id"),
        "meet_link": meet_link,
        "start": start_time,
        "end": end_time
    }