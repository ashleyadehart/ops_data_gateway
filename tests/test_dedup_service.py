from app.services.dedup_service import DedupService, InMemoryDedupStore


def test_dedup_detects_second_submission():
    store = InMemoryDedupStore()
    svc = DedupService(store=store)

    r1 = svc.check("a@example.com", "+15551234567")
    assert r1.is_duplicate is False

    r2 = svc.check("a@example.com", "+15551234567")
    assert r2.is_duplicate is True
    assert r2.duplicate_key == "a@example.com|+15551234567"
    