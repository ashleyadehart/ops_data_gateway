from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.models.common import TraceMeta, AuditMeta


# ---- INPUT (lenient) ----
class AddressIn(BaseModel):
    model_config = ConfigDict(extra="allow")

    line1: Optional[str] = None
    line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = "US"


class LeadRawIn(BaseModel):
    """
    Lenient input model:
    - optional fields to tolerate messy submissions
    - extra keys allowed (we'll capture them as raw_payload for auditing)
    """
    model_config = ConfigDict(extra="allow")

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    company: Optional[str] = None
    job_title: Optional[str] = None

    address: Optional[AddressIn] = None


class IntakeRequest(BaseModel):
    """
    Accept either a single lead or a batch.
    Exactly one of (lead, leads) should be provided.
    """
    lead: Optional[LeadRawIn] = None
    leads: Optional[List[LeadRawIn]] = None
    source: str = Field(default="api", examples=["api", "csv", "integration"])


# ---- STANDARDIZED OUTPUT ----
class AddressStandardized(BaseModel):
    line1: Optional[str] = None
    line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = "US"


class LeadStandardized(BaseModel):
    """
    Standardized lead shape after normalization.
    Missing values may remain None, but in consistent fields.
    """
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    company: Optional[str] = None
    job_title: Optional[str] = None

    address: Optional[AddressStandardized] = None


class DedupeResult(BaseModel):
    is_duplicate: bool
    duplicate_key: Optional[str] = None


class EnrichmentGeo(BaseModel):
    provider: Optional[str] = None
    formatted_address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    confidence: Optional[float] = None
    raw: Optional[Dict[str, Any]] = None


class CrmScore(BaseModel):
    score: Optional[int] = None
    scoring_model_version: Optional[str] = Field(default=None, alias="model_version")
    factors: List[str] = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True)


class DecisionOut(BaseModel):
    status: str = Field(..., examples=["approve", "needs_review", "reject"])
    reasons: List[str] = Field(default_factory=list)


class LeadIntakeResult(BaseModel):
    lead_id: str
    trace: TraceMeta
    audit: AuditMeta

    standardized: LeadStandardized

    validation_errors: List[Dict[str, Any]] = Field(default_factory=list)
    dedupe: DedupeResult
    enrichment: Optional[EnrichmentGeo] = None
    crm_score: Optional[CrmScore] = None
    decision: DecisionOut


class BatchSummary(BaseModel):
    total: int
    approved: int
    needs_review: int
    rejected: int
    duplicates: int
    invalid: int  # has validation errors (or missing required) leading to needs_review


class BatchIntakeResponse(BaseModel):
    results: List[LeadIntakeResult]
    summary: BatchSummary


class IntakeResponse(BaseModel):
    """
    Single-lead response wrapper. (Batch has its own endpoint/response)
    """
    result: LeadIntakeResult