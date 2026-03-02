import os
import shutil
from pathlib import Path
from typing import Dict

from app.ingestion.csv_reader import read_csv_file
from app.ingestion.validator import validate_schema
from app.ingestion.cleaner import clean_data
from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger()


class BatchIngestionService:
    def __init__(self):
        self.raw_path = settings.DATA_RAW_PATH
        self.processed_path = settings.DATA_PROCESSED_PATH
        self.failed_path = settings.DATA_FAILED_PATH

        os.makedirs(self.processed_path, exist_ok=True)
        os.makedirs(self.failed_path, exist_ok=True)

    def process_file(self, file_path: str) -> Dict:
        try:
            logger.info(f"Starting batch ingestion: {file_path}")

            df = read_csv_file(file_path)
            validate_schema(df)
            cleaned_df = clean_data(df)

            filename = Path(file_path).name
            output_path = os.path.join(self.processed_path, f"cleaned_{filename}")
            cleaned_df.to_csv(output_path, index=False)

            logger.info(f"Batch ingestion successful: output={output_path}, rows={len(cleaned_df)}")

            return {
                "status": "success",
                "rows_processed": int(len(cleaned_df)),
                "output_file": output_path,
            }

        except Exception as e:
            logger.exception(f"Batch ingestion failed for file={file_path}: {e}")

            failed_dest = os.path.join(self.failed_path, Path(file_path).name)
            try:
                shutil.move(file_path, failed_dest)
            except Exception as move_err:
                logger.exception(f"Failed to move file to failed folder: {move_err}")

            return {
                "status": "failed",
                "error": str(e),
                "failed_file": failed_dest,
            }