from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from threading import Lock
from typing import Deque, Dict, Optional


@dataclass(frozen=True)
class MetricsSnapshot:
    total: int
    approved: int
    needs_review: int
    rejected: int
    duplicates: int
    invalid: int


class MetricsStore:
    """
    In-memory metrics aggregator for summary reporting.
    Resets on service restart (fine for MVP).
    """
    def __init__(self, keep_last: int = 50) -> None:
        self._lock = Lock()
        self._counts: Dict[str, int] = {
            "total": 0,
            "approved": 0,
            "needs_review": 0,
            "rejected": 0,
            "duplicates": 0,
            "invalid": 0,
        }
        self._last_lead_ids: Deque[str] = deque(maxlen=keep_last)

    def record(
        self,
        lead_id: str,
        decision_status: str,
        is_duplicate: bool,
        is_invalid: bool,
    ) -> None:
        with self._lock:
            self._counts["total"] += 1
            if decision_status in ("approve", "needs_review", "reject"):
                self._counts[f"{decision_status}d" if decision_status == "reject" else decision_status] = self._counts.get(
                    f"{decision_status}d" if decision_status == "reject" else decision_status, 0
                )

            # fix naming explicitly
            if decision_status == "approve":
                self._counts["approved"] += 1
            elif decision_status == "needs_review":
                self._counts["needs_review"] += 1
            elif decision_status == "reject":
                self._counts["rejected"] += 1

            if is_duplicate:
                self._counts["duplicates"] += 1
            if is_invalid:
                self._counts["invalid"] += 1

            self._last_lead_ids.appendleft(lead_id)

    def snapshot(self) -> MetricsSnapshot:
        with self._lock:
            return MetricsSnapshot(
                total=self._counts["total"],
                approved=self._counts["approved"],
                needs_review=self._counts["needs_review"],
                rejected=self._counts["rejected"],
                duplicates=self._counts["duplicates"],
                invalid=self._counts["invalid"],
            )

    def last_lead_ids(self) -> list[str]:
        with self._lock:
            return list(self._last_lead_ids)