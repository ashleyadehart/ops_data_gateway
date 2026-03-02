from typing import List, Optional

from app.models.common import ErrorDetail
from app.models.lead import DecisionOut


class DecisionService:
    def decide(
        self,
        validation_errors: List[ErrorDetail],
        is_duplicate: bool,
        duplicate_key: Optional[str],
        score: Optional[int],
    ) -> DecisionOut:
        reasons: List[str] = []

        missing_required = any(e.code == "missing_required" for e in validation_errors)
        invalid_formats = any(e.code in ("invalid_email", "invalid_phone") for e in validation_errors)

        if missing_required:
            reasons.append("Missing required fields → needs_review (override)")
            return DecisionOut(status="needs_review", reasons=reasons)

        if invalid_formats:
            reasons.append("Invalid field formats → needs_review (override)")
            return DecisionOut(status="needs_review", reasons=reasons)

        # Duplicate override: don’t auto-approve duplicates
        if is_duplicate:
            reasons.append(f"Duplicate lead detected (email+phone): {duplicate_key} → needs_review (override)")
            return DecisionOut(status="needs_review", reasons=reasons)

        if score is None:
            reasons.append("No score available → needs_review")
            return DecisionOut(status="needs_review", reasons=reasons)

        if score >= 80:
            reasons.append(f"Score {score} >= 80 → approve")
            return DecisionOut(status="approve", reasons=reasons)

        if 50 <= score <= 79:
            reasons.append(f"Score {score} in 50–79 → needs_review")
            return DecisionOut(status="needs_review", reasons=reasons)

        reasons.append(f"Score {score} < 50 → reject")
        return DecisionOut(status="reject", reasons=reasons)