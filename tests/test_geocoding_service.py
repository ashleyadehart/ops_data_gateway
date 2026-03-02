import httpx

from app.models.lead import LeadStandardized, AddressStandardized
from app.services.geocoding_service import GeocodingService


def test_geocoding_service_parses_success(monkeypatch):
    # Force API key presence for test
    monkeypatch.setenv("OPENCAGE_API_KEY", "testkey")

    # Build a MockTransport response
    def handler(request: httpx.Request) -> httpx.Response:
        payload = {
            "results": [
                {
                    "formatted": "Lexington, KY, USA",
                    "confidence": 7,
                    "geometry": {"lat": 38.0406, "lng": -84.5037},
                }
            ]
        }
        return httpx.Response(200, json=payload)

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport)

    svc = GeocodingService(client=client)

    lead = LeadStandardized(
        first_name="Ashley",
        email="ashley@example.com",
        phone="+15551234567",
        address=AddressStandardized(city="Lexington", state="KY", country="US"),
    )

    attempt = svc.geocode(lead)
    assert attempt.error_message is None
    assert attempt.enrichment is not None
    assert attempt.enrichment.latitude == 38.0406
    assert attempt.enrichment.longitude == -84.5037
    assert attempt.enrichment.formatted_address == "Lexington, KY, USA"
    assert attempt.enrichment.confidence == 0.7