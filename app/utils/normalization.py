import re
from typing import Optional


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_email(email: Optional[str]) -> Optional[str]:
    if not email:
        return None
    cleaned = email.strip().lower()
    return cleaned or None


def is_valid_email(email: Optional[str]) -> bool:
    if not email:
        return False
    return bool(_EMAIL_RE.match(email))


def normalize_phone(phone: Optional[str]) -> Optional[str]:
    """
    Simple, US-focused normalization for portfolio demo:
    - Keep digits only
    - If 10 digits -> +1XXXXXXXXXX
    - If 11 digits starting with 1 -> +1XXXXXXXXXX
    - Else return None (invalid)
    """
    if not phone:
        return None

    digits = re.sub(r"\D+", "", phone)

    if len(digits) == 10:
        return f"+1{digits}"
    if len(digits) == 11 and digits.startswith("1"):
        return f"+{digits}"

    return None


def clean_name(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    cleaned = value.strip()
    return cleaned or None