from fastapi import APIRouter

from app.models.report import SummaryReportResponse
from app.routers.intake import _service  # reuse the same service instance w/ same metrics store

router = APIRouter(prefix="/v1/reports", tags=["reports"])


@router.get("/summary", response_model=SummaryReportResponse)
def get_summary():
    snap = _service.metrics_store.snapshot()
    last_ids = _service.metrics_store.last_lead_ids()

    return SummaryReportResponse(
        total=snap.total,
        approved=snap.approved,
        needs_review=snap.needs_review,
        rejected=snap.rejected,
        duplicates=snap.duplicates,
        invalid=snap.invalid,
        last_lead_ids=last_ids,
    )