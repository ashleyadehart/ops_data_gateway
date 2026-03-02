from typing import List, Optional

from app.models.common import ErrorDetail
from app.models.lead import LeadStandardized
from app.utils.normalization import is_valid_email


class ValidationService:
    """
    Validates business requirements without hard-failing the request.
    Produces structured ErrorDetail records for audit-friendly output.
    """

    REQUIRED_FIELDS = ("email", "phone")

    def validate(self, lead: LeadStandardized) -> List[ErrorDetail]:
        errors: List[ErrorDetail] = []

        # Required email + phone
        for field in self.REQUIRED_FIELDS:
            if not getattr(lead, field, None):
                errors.append(
                    ErrorDetail(
                        code="missing_required",
                        field=field,
                        message=f"Missing required field: {field}",
                        severity="error",
                    )
                )

        # Require at least one name field
        if not (lead.first_name or lead.last_name):
            errors.append(
                ErrorDetail(
                    code="missing_required",
                    field="first_name|last_name",
                    message="At least one of first_name or last_name is required.",
                    severity="error",
                )
            )

        # Email format (only if present)
        if lead.email and not is_valid_email(lead.email):
            errors.append(
                ErrorDetail(
                    code="invalid_email",
                    field="email",
                    message="Email format is invalid.",
                    severity="error",
                )
            )

        # Phone validity: our normalizer returns None if invalid; if raw existed but normalized missing,
        # that will show up as missing_required already. If later we want a separate invalid_phone code,
        # we can add raw-vs-normalized comparison in intake service.
        # For now, missing_required covers it.

        return errors