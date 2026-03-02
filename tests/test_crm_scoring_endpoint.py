from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_internal_crm_score_endpoint():
    payload = {
        "email": "ashley@example.com",
        "phone": "+15551234567",
        "company": "Acme",
        "job_title": "Analyst",
        "has_validation_errors": False,
        "is_duplicate": False,
        "geo_confidence": 0.8
    }
    r = client.post("/internal/crm/score", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "score" in data
    assert data["score"] >= 50
    assert data["model_version"] == "crm-sim-v1"
    assert isinstance(data["factors"], list)