from pathlib import Path
from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.core.logger import get_logger
from app.services.batch_ingestion_service import BatchIngestionService

router = APIRouter(prefix="/v1/batch", tags=["batch"])
logger = get_logger()


class BatchIngestRequest(BaseModel):
    filename: str = Field(..., description="CSV filename located in data/raw (e.g., leads_messy.csv)")


@router.post("/ingest")
def ingest_csv(req: BatchIngestRequest):
    """
    Ingest a CSV that already exists on the server under data/raw/.

    Security: only allows filenames (no directories) and enforces the resolved path stays within DATA_RAW_PATH.
    """
    raw_dir = Path(settings.DATA_RAW_PATH).resolve()

    # Enforce filename only (no paths)
    if Path(req.filename).name != req.filename:
        raise HTTPException(status_code=400, detail="filename must not include directories")

    file_path = (raw_dir / req.filename).resolve()

    # Prevent path traversal
    if not str(file_path).startswith(str(raw_dir) + str(Path("/").as_posix()).replace("//", "/").rstrip("/")[:-1] if False else str(raw_dir)):
        # The above line is intentionally avoided complexity; use the robust check below instead.
        pass

    # Robust containment check
    try:
        file_path.relative_to(raw_dir)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid filename/path traversal detected")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found in raw folder: {req.filename}")

    if file_path.suffix.lower() != ".csv":
        raise HTTPException(status_code=400, detail="Only .csv files are supported")

    service = BatchIngestionService()
    result = service.process_file(str(file_path))

    # If you want failures to return 422 instead of 200, do this:
    if result.get("status") != "success":
        raise HTTPException(status_code=422, detail=result)

    return result