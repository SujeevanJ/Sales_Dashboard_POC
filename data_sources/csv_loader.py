# data_sources/csv_loader.py
import pandas as pd

def load_csv_data(file):
    if file is None:
        return None
    try:
        if file.name.endswith(".csv"):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        df.columns = df.columns.str.strip().str.lower()

        column_map = {
            "deal_id": "Deal_ID", "id": "Deal_ID",
            "account": "Account", "company": "Account",
            "deal_name": "Deal_Name", "dealname": "Deal_Name", "name": "Deal_Name",
            "stage": "Stage",
            "value": "Value", "amount": "Value",
            "close_date": "Close_Date", "closedate": "Close_Date", "close date": "Close_Date",
            "health": "Health"
        }
        df.rename(columns=column_map, inplace=True)

        required = ["Deal_ID", "Account", "Deal_Name", "Stage", "Value", "Close_Date", "Health"]
        for col in required:
            if col not in df.columns:
                df[col] = None

        return (df[required], None, None)
    except Exception as e:
        print("CSV Loader Error:", e)
        return None