from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_batch_intake_returns_summary():
    payload = {
        "source": "api",
        "leads": [
            {
                "first_name": "Ashley",
                "email": "ASHLEY@EXAMPLE.COM",
                "phone": "(555) 123-4567"
            },
            {
                "first_name": "NoPhone",
                "email": "nophone@example.com",
                "phone": ""
            },
            {
                "first_name": "AshleyDup",
                "email": "ashley@example.com",
                "phone": "5551234567"
            }
        ]
    }

    resp = client.post("/v1/leads/batch", json=payload)
    assert resp.status_code == 200

    data = resp.json()
    assert data["summary"]["total"] == 3
    assert data["summary"]["duplicates"] == 1
    assert data["summary"]["invalid"] >= 1  # missing phone