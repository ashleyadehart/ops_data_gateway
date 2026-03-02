from __future__ import annotations

from typing import Optional

import httpx

from app.core.config import settings
from app.models.crm import CrmScoreRequest, CrmScoreResponse


class CrmClient:
    """
    Internal API client (still over HTTP) to simulate a real microservice call boundary.
    """

    def __init__(self, client: Optional[httpx.Client] = None) -> None:
        self._client = client or httpx.Client(timeout=settings.crm_timeout_seconds)

    def score(self, payload: CrmScoreRequest) -> CrmScoreResponse:
        url = f"{settings.crm_base_url}/internal/crm/score"
        resp = self._client.post(url, json=payload.model_dump(mode="json"))

        if resp.status_code != 200:
            raise RuntimeError(f"CRM scoring failed: HTTP {resp.status_code}")

        return CrmScoreResponse.model_validate(resp.json())