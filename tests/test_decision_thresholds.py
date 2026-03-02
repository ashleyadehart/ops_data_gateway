from app.services.decision_service import DecisionService

def test_decision_thresholds():
    svc = DecisionService()

    # approve
    d = svc.decide(validation_errors=[], is_duplicate=False, duplicate_key=None, score=80)
    assert d.status == "approve"

    # needs_review
    d = svc.decide(validation_errors=[], is_duplicate=False, duplicate_key=None, score=70)
    assert d.status == "needs_review"

    # reject
    d = svc.decide(validation_errors=[], is_duplicate=False, duplicate_key=None, score=20)
    assert d.status == "reject"