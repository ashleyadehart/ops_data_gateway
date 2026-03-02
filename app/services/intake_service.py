import time
from typing import Any, Dict, Optional

from app.models.common import AuditMeta, ErrorDetail, TraceMeta
from app.models.crm import CrmScoreRequest
from app.models.lead import (
    AddressStandardized,
    DedupeResult,
    LeadIntakeResult,
    LeadRawIn,
    LeadStandardized,
)

from app.services.crm_client import CrmClient
from app.services.dedup_service import DedupService
from app.services.decision_service import DecisionService
from app.services.geocoding_service import GeocodingService
from app.services.validation_service import ValidationService
from app.services.metrics_store import MetricsStore
from app.utils.ids import get_or_create_trace_id, new_uuid
from app.utils.normalization import clean_name, normalize_email, normalize_phone
from app.utils.time import utcnow

class LeadIntakeService:
    def __init__(
        self,
        validation_service: Optional[ValidationService] = None,
        decision_service: Optional[DecisionService] = None,
        dedup_service: Optional[DedupService] = None,
        geocoding_service: Optional[GeocodingService] = None,
        crm_client: Optional[CrmClient] = None,
        metrics_store: Optional[MetricsStore] = None, 
    ):
        self.validation_service = validation_service or ValidationService()
        self.decision_service = decision_service or DecisionService()
        self.dedup_service = dedup_service or DedupService()
        self.geocoding_service = geocoding_service or GeocodingService()
        self.crm_client = crm_client or CrmClient()
        self.metrics_store = metrics_store or MetricsStore() 

    def _standardize(self, lead_in: LeadRawIn) -> LeadStandardized:
        addr_out = None
        if lead_in.address:
            addr_out = AddressStandardized(
                line1=clean_name(getattr(lead_in.address, "line1", None)),
                line2=clean_name(getattr(lead_in.address, "line2", None)),
                city=clean_name(getattr(lead_in.address, "city", None)),
                state=clean_name(getattr(lead_in.address, "state", None)),
                postal_code=clean_name(getattr(lead_in.address, "postal_code", None)),
                country=clean_name(getattr(lead_in.address, "country", "US")) or "US",
            )

        return LeadStandardized(
            first_name=clean_name(lead_in.first_name),
            last_name=clean_name(lead_in.last_name),
            email=normalize_email(lead_in.email),
            phone=normalize_phone(lead_in.phone),
            company=clean_name(lead_in.company),
            job_title=clean_name(lead_in.job_title),
            address=addr_out,
        )

    def process_single(
        self,
        lead_in: LeadRawIn,
        source: str,
        trace_id: Optional[str] = None,
    ) -> LeadIntakeResult:
        start = time.perf_counter()

        lead_id = new_uuid()
        trace = get_or_create_trace_id(trace_id)

        standardized = self._standardize(lead_in)

        # Preserve raw input for audit (including extra messy fields)
        raw_payload: Dict[str, Any] = lead_in.model_dump(mode="json")

        # Validate (non-fatal)
        validation_errors = self.validation_service.validate(standardized)

        # Dedupe check (email + phone after normalization)
        dedup = self.dedup_service.check(
            email=standardized.email,
            phone=standardized.phone,
        )

        # Geocoding enrichment (non-fatal)
        geo_attempt = self.geocoding_service.geocode(standardized)
        enrichment = geo_attempt.enrichment

        if geo_attempt.error_message:
            validation_errors.append(
                ErrorDetail(
                    code="enrichment_failed",
                    field="address",
                    message=geo_attempt.error_message,
                    severity="warning",
                )
            )

        # CRM scoring (non-fatal: if it fails, score stays None)
        crm_score_out: Optional[Dict[str, Any]] = None
        try:
            crm_req = CrmScoreRequest(
                email=standardized.email,
                phone=standardized.phone,
                company=standardized.company,
                job_title=standardized.job_title,
                has_validation_errors=len(validation_errors) > 0,
                is_duplicate=dedup.is_duplicate,
                geo_confidence=enrichment.confidence if enrichment else None,
            )

            crm_resp = self.crm_client.score(crm_req)

            crm_score_out = {
                "score": crm_resp.score,
                "model_version": crm_resp.scoring_model_version,  # alias-safe -> "model_version"
                "factors": crm_resp.factors,
            }
        except Exception as e:
            validation_errors.append(
                ErrorDetail(
                    code="crm_scoring_failed",
                    field=None,
                    message=f"CRM scoring failed: {e.__class__.__name__}",
                    severity="warning",
                )
            )

        score_value = crm_score_out["score"] if crm_score_out else None

        # Decision based on score thresholds with overrides
        decision = self.decision_service.decide(
            validation_errors=validation_errors,
            is_duplicate=dedup.is_duplicate,
            duplicate_key=dedup.duplicate_key,
            score=score_value,
        )

        is_invalid = len(validation_errors) > 0

        self.metrics_store.record(
            lead_id=lead_id,
            decision_status=decision.status,
            is_duplicate=dedup.is_duplicate,
            is_invalid=is_invalid,
        )

        processing_ms = int((time.perf_counter() - start) * 1000)

        return LeadIntakeResult(
            lead_id=lead_id,
            trace=TraceMeta(
                trace_id=trace,
                received_at=utcnow(),
                processing_ms=processing_ms,
            ),
            audit=AuditMeta(
                source=source,
                raw_payload=raw_payload,
            ),
            standardized=standardized,
            validation_errors=[e.model_dump(mode="json") for e in validation_errors],
            dedupe=DedupeResult(
                is_duplicate=dedup.is_duplicate,
                duplicate_key=dedup.duplicate_key,
            ),
            enrichment=enrichment,
            crm_score=crm_score_out,
            decision=decision,
        )