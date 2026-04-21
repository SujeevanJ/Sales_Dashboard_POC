# data_sources/call_logs_loader.py

import pandas as pd
from datetime import datetime


def load_call_logs():
    """
    Simulated call logs (can be replaced with Twilio later)
    """

    try:
        data = [
            {
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Type": "Call",
                "Account": "Acme Corp",
                "Deal_ID": None,
                "Contact": "client@acme.com",
                "Summary": "Follow-up call regarding proposal",
                "Mapped_By_AI": "Call System"
            },
            {
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Type": "Call",
                "Account": "Beta Dynamics",
                "Deal_ID": None,
                "Contact": "client@beta.com",
                "Summary": "Discussed pricing and next steps",
                "Mapped_By_AI": "Call System"
            }
        ]

        return pd.DataFrame(data)

    except Exception as e:
        print("Call Logs Error:", e)
        return None