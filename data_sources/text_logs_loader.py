# data_sources/text_logs_loader.py

import pandas as pd
from datetime import datetime


def load_text_logs():
    """
    Simulated SMS / text interactions
    """

    try:
        data = [
            {
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Type": "SMS",
                "Account": "Gamma Solutions",
                "Deal_ID": None,
                "Contact": "+919999999999",
                "Summary": "Client asked for updated proposal",
                "Mapped_By_AI": "SMS Parser"
            },
            {
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Type": "SMS",
                "Account": "Delta Innovations",
                "Deal_ID": None,
                "Contact": "+918888888888",
                "Summary": "Follow-up reminder sent",
                "Mapped_By_AI": "SMS Parser"
            }
        ]

        return pd.DataFrame(data)

    except Exception as e:
        print("Text Logs Error:", e)
        return None