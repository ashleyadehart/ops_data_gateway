from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_summary_report_endpoint_exists():
    r = client.get("/v1/reports/summary")
    assert r.status_code == 200
    data = r.json()
    assert "total" in data
    assert "approved" in data