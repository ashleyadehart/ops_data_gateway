from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str = Field(..., examples=["missing_required", "invalid_email", "invalid_phone"])
    field: Optional[str] = Field(default=None, examples=["email", "phone", "address.postal_code"])
    message: str
    severity: str = Field(default="error", examples=["error", "warning"])


class TraceMeta(BaseModel):
    trace_id: str
    received_at: datetime
    processing_ms: Optional[int] = None


class AuditMeta(BaseModel):
    source: str = Field(default="api", description="Where the lead came from: api|csv|integration")
    raw_payload: Dict[str, Any] = Field(default_factory=dict, description="Preserved messy input fields")