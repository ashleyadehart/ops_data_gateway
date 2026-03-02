import pandas as pd
from pathlib import Path
from app.core.logger import get_logger

logger = get_logger()

def read_csv_file(file_path: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Successfully loaded file: {file_path}")
        return df
    except Exception as e:
        logger.error(f"Failed to read CSV: {e}")
        raise