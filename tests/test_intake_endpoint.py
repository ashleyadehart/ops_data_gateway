from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_intake_missing_required_fields_returns_needs_review():
    payload = {
        "source": "api",
        "lead": {
            "first_name": "Ashley",
            "email": "",   # missing
            "phone": ""    # missing
        }
    }

    resp = client.post("/v1/leads/intake", json=payload)
    assert resp.status_code == 200

    data = resp.json()
    assert data["result"]["decision"]["status"] == "needs_review"
    # should include missing_required errors
    codes = [e["code"] for e in data["result"]["validation_errors"]]
    assert "missing_required" in codes