from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class CrmScoreRequest(BaseModel):
    """
    What we send to the internal CRM scoring service.
    Keep it minimal and stable.
    """
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    job_title: Optional[str] = None

    # Signals computed by our gateway pipeline
    has_validation_errors: bool = False
    is_duplicate: bool = False
    geo_confidence: Optional[float] = None


class CrmScoreResponse(BaseModel):
    """
    What the internal CRM scoring service returns.
    """
    score: int
    scoring_model_version: str = Field(..., alias="model_version")
    factors: List[str] = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True)