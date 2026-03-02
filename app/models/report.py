from pydantic import BaseModel, Field


class SummaryReportResponse(BaseModel):
    total: int
    approved: int
    needs_review: int
    rejected: int
    duplicates: int
    invalid: int
    last_lead_ids: list[str] = Field(default_factory=list)