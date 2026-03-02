from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import httpx

from app.core.config import settings
from app.models.lead import EnrichmentGeo, LeadStandardized


OPENCAGE_ENDPOINT = "https://api.opencagedata.com/geocode/v1/json"


@dataclass(frozen=True)
class GeocodeAttempt:
    enrichment: Optional[EnrichmentGeo]
    error_message: Optional[str]


class GeocodingService:
    """
    External API integration (OpenCage) via httpx.
    Non-fatal: on failure, returns (None, error_message).
    """

    def __init__(self, client: Optional[httpx.Client] = None) -> None:
        self._client = client or httpx.Client(timeout=settings.geocoding_timeout_seconds)

    def _build_query(self, lead: LeadStandardized) -> Optional[str]:
        if not lead.address:
            return None

        parts = [
            lead.address.line1,
            lead.address.line2,
            lead.address.city,
            lead.address.state,
            lead.address.postal_code,
            lead.address.country,
        ]
        parts = [p.strip() for p in parts if p and p.strip()]

        if not parts:
            return None

        return ", ".join(parts)

    def geocode(self, lead: LeadStandardized) -> GeocodeAttempt:
        if settings.geocoding_provider.lower() != "opencage":
            return GeocodeAttempt(None, f"Unsupported geocoding provider: {settings.geocoding_provider}")

        if not settings.opencage_api_key:
            return GeocodeAttempt(None, "Missing OPENCAGE_API_KEY")

        q = self._build_query(lead)
        if not q:
            # No usable address — this is not an error; we just skip enrichment.
            return GeocodeAttempt(None, None)

        params = {
            "key": settings.opencage_api_key,
            "q": q,
            "limit": 1,
            "no_annotations": 1,
        }

        try:
            resp = self._client.get(OPENCAGE_ENDPOINT, params=params)
        except httpx.TimeoutException:
            return GeocodeAttempt(None, "Geocoding timeout")
        except httpx.RequestError as e:
            return GeocodeAttempt(None, f"Geocoding request error: {e.__class__.__name__}")

        # Handle rate limit / quota / auth problems explicitly (common for geocoding APIs)
        if resp.status_code in (402, 403, 429):
            try:
                payload = resp.json()
                msg = payload.get("status", {}).get("message") or f"HTTP {resp.status_code}"
            except Exception:
                msg = f"HTTP {resp.status_code}"
            return GeocodeAttempt(None, f"Geocoding refused: {msg}")

        if resp.status_code != 200:
            return GeocodeAttempt(None, f"Geocoding failed with HTTP {resp.status_code}")

        try:
            data = resp.json()
        except Exception:
            return GeocodeAttempt(None, "Geocoding returned invalid JSON")

        results = data.get("results") or []
        if not results:
            return GeocodeAttempt(
                EnrichmentGeo(provider="opencage", raw=data),
                "No geocoding results",
            )

        best = results[0]
        geometry = best.get("geometry") or {}
        formatted = best.get("formatted")
        conf = best.get("confidence")  # OpenCage confidence is 0-10 :contentReference[oaicite:2]{index=2}

        enrichment = EnrichmentGeo(
            provider="opencage",
            formatted_address=formatted,
            latitude=geometry.get("lat"),
            longitude=geometry.get("lng"),
            confidence=(float(conf) / 10.0) if isinstance(conf, (int, float)) else None,
            raw=best,
        )

        return GeocodeAttempt(enrichment=enrichment, error_message=None)