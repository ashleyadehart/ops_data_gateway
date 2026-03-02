from __future__ import annotations

from fastapi import APIRouter

from app.models.crm import CrmScoreRequest, CrmScoreResponse

router = APIRouter(prefix="/internal/crm", tags=["internal-crm"])


@router.post("/score", response_model=CrmScoreResponse)
def score_lead(payload: CrmScoreRequest) -> CrmScoreResponse:
    """
    Simulated internal CRM scoring logic (deterministic + explainable).
    """
    score = 50
    factors = ["base_score=50"]

    if payload.company:
        score += 10
        factors.append("company_present=+10")

    if payload.job_title:
        score += 10
        factors.append("job_title_present=+10")

    if payload.geo_confidence is not None and payload.geo_confidence >= 0.7:
        score += 10
        factors.append("geo_confidence>=0.7=+10")

    if not payload.has_validation_errors:
        score += 10
        factors.append("no_validation_errors=+10")

    if not payload.is_duplicate:
        score += 10
        factors.append("not_duplicate=+10")

    # Clamp to 0–100
    score = max(0, min(100, score))

    return CrmScoreResponse(
        score=score,
        model_version="crm-sim-v1",
        factors=factors,
    )