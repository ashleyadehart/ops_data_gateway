from app.utils.normalization import normalize_email, normalize_phone


def test_normalize_email():
    assert normalize_email("  ASHLEY@EXAMPLE.COM ") == "ashley@example.com"
    assert normalize_email("") is None
    assert normalize_email(None) is None


def test_normalize_phone_us():
    assert normalize_phone("(555) 123-4567") == "+15551234567"
    assert normalize_phone("1-555-123-4567") == "+15551234567"
    assert normalize_phone("5551234567") == "+15551234567"
    assert normalize_phone("123") is None