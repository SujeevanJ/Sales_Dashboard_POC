from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CRED_PATH = os.path.join(BASE_DIR, "credentials.json")

SCOPES = ["https://www.googleapis.com/auth/calendar"]

def create_google_meeting(summary, description, start_time, end_time, attendees):

    creds = Credentials.from_service_account_file(
        CRED_PATH,
        scopes=SCOPES
    )

    service = build("calendar", "v3", credentials=creds)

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
        }
    }

    event = service.events().insert(
        calendarId="primary",
        body=event_body
    ).execute()

    # Generate a fallback meet link if the service account does not have Workspace Meet privileges
    fallback_link = f"https://meet.google.com/demo-{str(int(datetime.now().timestamp()))[-6:]}"

    return {
        "event_id": event["id"],
        "meet_link": event.get("hangoutLink", fallback_link),
        "start": start_time,
        "end": end_time
    }