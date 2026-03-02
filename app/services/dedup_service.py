from __future__ import annotations

from dataclasses import dataclass
from threading import Lock
from typing import Optional


@dataclass(frozen=True)
class DedupCheckResult:
    is_duplicate: bool
    duplicate_key: Optional[str]


class InMemoryDedupStore:
    """
    Simple in-memory store for dedupe keys.
    Swappable later with Redis/DB.
    """
    def __init__(self) -> None:
        self._seen: set[str] = set()
        self._lock = Lock()

    def check_and_add(self, key: str) -> bool:
        """
        Returns True if key was already seen (duplicate).
        Otherwise adds key and returns False.
        """
        with self._lock:
            if key in self._seen:
                return True
            self._seen.add(key)
            return False


class DedupService:
    def __init__(self, store: Optional[InMemoryDedupStore] = None) -> None:
        self.store = store or InMemoryDedupStore()

    def build_key(self, email: Optional[str], phone: Optional[str]) -> Optional[str]:
        if not email or not phone:
            return None
        return f"{email}|{phone}"

    def check(self, email: Optional[str], phone: Optional[str]) -> DedupCheckResult:
        key = self.build_key(email, phone)
        if not key:
            return DedupCheckResult(is_duplicate=False, duplicate_key=None)

        is_dup = self.store.check_and_add(key)
        return DedupCheckResult(is_duplicate=is_dup, duplicate_key=key)