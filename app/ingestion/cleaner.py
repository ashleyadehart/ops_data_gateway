import pandas as pd

def clean_data(df):
    df = df.dropna(subset=["record_id"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"])
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    return df