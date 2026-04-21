# data_sources/aggregator.py

import pandas as pd

# ====================== REQUIRED SCHEMAS ======================

DEALS_SCHEMA = [
    "Deal_ID",
    "Account",
    "Deal_Name",
    "Stage",
    "Value",
    "Close_Date",
    "Health",
    "Risk_Alerts",
    "Engagement_Score",
    "Playbook_Adherence",
    "Last_Activity",
    "Competitor_Signals"
]

INTERACTIONS_SCHEMA = [
    "Date",
    "Type",
    "Account",
    "Deal_ID",
    "Contact",
    "Summary",
    "Mapped_By_AI"
]


# ====================== HELPER FUNCTIONS ======================

def _ensure_schema(df: pd.DataFrame, required_cols: list):
    """
    Ensure dataframe has required columns.
    Missing columns are added with None values.
    """
    if df is None or df.empty:
        return df

    df = df.copy()
    df.columns = df.columns.str.strip()

    for col in required_cols:
        if col not in df.columns:
            df[col] = None

    return df[required_cols]


def _merge_data(base: pd.DataFrame, new: pd.DataFrame, schema: list):
    """
    Safely merge two dataframes with schema alignment
    """
    if new is None or new.empty:
        return base

    if base is None or base.empty:
        return _ensure_schema(new, schema)

    base = _ensure_schema(base, schema)
    new = _ensure_schema(new, schema)

    return pd.concat([base, new], ignore_index=True)


# ====================== MAIN AGGREGATOR ======================

def enrich_all_sources(
    deals_df: pd.DataFrame,
    accounts_df: pd.DataFrame,
    interactions_df: pd.DataFrame,
    csv_data=None,
    call_logs=None,
    text_logs=None
):
    """
    Merge all additional data sources into existing dataframes
    WITHOUT breaking schema
    """

    # ---------------- DEALS ----------------
    if csv_data and isinstance(csv_data, tuple):
        csv_deals = csv_data[0]
        deals_df = _merge_data(deals_df, csv_deals, DEALS_SCHEMA)

    # ---------------- INTERACTIONS ----------------
    interactions_df = _merge_data(interactions_df, call_logs, INTERACTIONS_SCHEMA)
    interactions_df = _merge_data(interactions_df, text_logs, INTERACTIONS_SCHEMA)

    # ---------------- FINAL SAFETY ----------------
    deals_df = _ensure_schema(deals_df, DEALS_SCHEMA)
    interactions_df = _ensure_schema(interactions_df, INTERACTIONS_SCHEMA)

    return deals_df, accounts_df, interactions_df