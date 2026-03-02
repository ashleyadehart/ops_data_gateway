from app.ingestion.schema import REQUIRED_COLUMNS

def validate_schema(df):
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    return True