from fastapi import APIRouter, Header, HTTPException

from app.models.lead import (
    IntakeRequest,
    IntakeResponse,
    BatchIntakeResponse,
)
from app.services.intake_service import LeadIntakeService

router = APIRouter(prefix="/v1/leads", tags=["leads"])

# Single shared service instance (keeps dedupe memory consistent)
_service = LeadIntakeService()


@router.post("/intake", response_model=IntakeResponse)
def intake_lead(
    payload: IntakeRequest,
    x_trace_id: str | None = Header(default=None),
):
    """
    Process a single lead.
    """
    if payload.lead is None:
        raise HTTPException(
            status_code=400,
            detail="Provide 'lead' for this endpoint. Use /v1/leads/batch for batches.",
        )

    result = _service.process_single(
        lead_in=payload.lead,
        source=payload.source,
        trace_id=x_trace_id,
    )

    return IntakeResponse(result=result)


@router.post("/batch", response_model=BatchIntakeResponse)
def intake_batch(
    payload: IntakeRequest,
    x_trace_id: str | None = Header(default=None),
):
    """
    Process multiple leads independently.
    Always returns 200 with per-lead outcomes.
    """
    if not payload.leads:
        raise HTTPException(
            status_code=400,
            detail="Provide non-empty 'leads' list for batch intake.",
        )

    results = []

    for lead in payload.leads:
        result = _service.process_single(
            lead_in=lead,
            source=payload.source,
            trace_id=x_trace_id,
        )
        results.append(result)

    total = len(results)
    approved = sum(1 for r in results if r.decision.status == "approve")
    needs_review = sum(1 for r in results if r.decision.status == "needs_review")
    rejected = sum(1 for r in results if r.decision.status == "reject")
    duplicates = sum(1 for r in results if r.dedupe.is_duplicate)
    invalid = sum(1 for r in results if len(r.validation_errors) > 0)

    return BatchIntakeResponse(
        results=results,
        summary={
            "total": total,
            "approved": approved,
            "needs_review": needs_review,
            "rejected": rejected,
            "duplicates": duplicates,
            "invalid": invalid,
        },
    )