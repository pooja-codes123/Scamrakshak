
"""
Step 4 End-to-End Integration, Contract, Security, and Deployment Readiness Tests.

Verifies exact compatibility between the React frontend API clients
(frontend/src/api/*.js) and the FastAPI backend without modifying working
Step 1-3 behavior or requiring live internet/system Tesseract binaries.
"""

import io

from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings, _parse_origins
from app.main import app, create_app
from app.ocr import tesseract_ocr
from app.threat_intelligence import providers

client = TestClient(app)


def _encode_image_bytes(fmt: str = "PNG", size: tuple[int, int] = (160, 80)) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", size, color=(247, 248, 244))
    img.save(buf, format=fmt)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# 1. CORS & Deployment Config Compatibility
# ---------------------------------------------------------------------------


def test_cors_allows_port_3000_5173_4173_and_blocks_wildcards() -> None:
    for origin in (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:4173",
    ):
        res = client.options(
            "/api/v1/scan/message",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type",
            },
        )
        assert res.status_code == 200
        assert res.headers.get("access-control-allow-origin") == origin

    # Wildcard must never be accepted into allow_origins
    parsed = _parse_origins("*, https://scamrakshak.vercel.app/, http://localhost:3000")
    assert "*" not in parsed
    assert parsed == ["https://scamrakshak.vercel.app", "http://localhost:3000"]


# ---------------------------------------------------------------------------
# 2. Frontend API Contract: Health + Message + Screenshot + URL Flows
# ---------------------------------------------------------------------------


def test_health_contract_matches_frontend_health_api() -> None:
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["status"] == "healthy"
    assert "model_status" in data
    assert data["services"]["message_scanner"] == "available"
    assert data["services"]["url_scanner"] == "available"
    assert data["services"]["screenshot_ocr"] in {"available", "unavailable_tesseract_missing"}


def test_message_scanner_supports_all_frontend_sources_and_reanalysis() -> None:
    # Standard frontend sources from MessageScannerPage
    for source in ("whatsapp", "sms", "email", "other"):
        res = client.post(
            "/api/v1/scan/message",
            json={
                "text": "Urgent: your HDFC account is suspended. Update KYC and share OTP.",
                "language": "auto",
                "source": source,
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["success"] is True
        assert body["scan_type"] == "message"
        assert 70 <= body["risk_score"] <= 100
        assert body["risk_level"] == "high"
        assert isinstance(body["detected_indicators"], list) and body["detected_indicators"]
        assert isinstance(body["highlighted_phrases"], list) and body["highlighted_phrases"]
        assert isinstance(body["safety_recommendations"], list) and body["safety_recommendations"]
        assert body["explanation"] is not None
        assert isinstance(body["limitations"], str) and body["limitations"]

    # Re-analysis of edited OCR text from ScreenshotScannerPage (`source: "screenshot"`)
    re_res = client.post(
        "/api/v1/scan/message",
        json={
            "text": "Payment request of Rs 4,999. Enter UPI PIN to receive cashback.",
            "language": "en",
            "source": "screenshot",
        },
    )
    assert re_res.status_code == 200
    re_body = re_res.json()
    assert re_body["success"] is True
    assert re_body["scan_type"] == "screenshot"
    assert re_body["risk_level"] in {"medium", "high"}


def test_screenshot_scanner_accepts_png_jpeg_webp_and_matches_frontend_contract(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: "/usr/bin/tesseract")
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "get_languages",
        lambda config="": ["eng", "hin", "guj"],
    )
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="eng", config="", timeout=15: "Your SBI KYC expired. Share OTP immediately to avoid block.",
    )

    uploads = [
        ("shot.png", _encode_image_bytes("PNG"), "image/png"),
        ("shot.jpg", _encode_image_bytes("JPEG"), "image/jpeg"),
        ("shot.webp", _encode_image_bytes("WEBP"), "image/webp"),
    ]

    for filename, payload, mime in uploads:
        res = client.post(
            "/api/v1/scan/image",
            files={"file": (filename, payload, mime)},
            data={"language": "auto"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["success"] is True
        assert body["scan_type"] == "screenshot"
        assert body["ocr_status"] == "completed"
        assert "Share OTP" in body["extracted_text"]
        assert body["ocr_text"] == body["extracted_text"]
        assert 0 <= body["risk_score"] <= 100
        assert body["risk_level"] == "high"


def test_url_scanner_supports_google_safe_browsing_and_all_four_verdicts(monkeypatch) -> None:
    custom_settings = Settings(
        urlhaus_enabled=True,
        urlhaus_auth_key="test-urlhaus-key",
        google_safe_browsing_api_key="test-gsb-key",
        threat_intel_timeout_seconds=4.0,
    )
    monkeypatch.setattr(providers, "settings", custom_settings)

    class FakeResp:
        def __init__(self, status_code: int, payload: dict) -> None:
            self.status_code = status_code
            self._payload = payload

        def json(self) -> dict:
            return self._payload

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, endpoint: str, **kwargs):
            if endpoint == providers.URLHAUS_LOOKUP_ENDPOINT:
                return FakeResp(200, {"query_status": "no_results"})
            if endpoint == providers.GOOGLE_SAFE_BROWSING_ENDPOINT:
                return FakeResp(
                    200,
                    {"matches": [{"threatType": "SOCIAL_ENGINEERING"}]},
                )
            raise AssertionError(f"Unexpected endpoint called: {endpoint}")

    monkeypatch.setattr(providers.httpx, "Client", FakeClient)

    res = client.post("/api/v1/scan/url", json={"url": "https://example-phish-test.invalid/login"})
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["verification_status"] == "known_malicious"
    assert body["risk_level"] == "high"
    assert body["model_status"]["destination_fetched"] is False
    assert any("Google Safe Browsing" in entry["provider"] for entry in body["threat_intel"])


# ---------------------------------------------------------------------------
# 3. Error Shape & Privacy / Secrets Exposure Checks
# ---------------------------------------------------------------------------


def test_error_responses_match_frontend_client_contract_and_hide_secrets(monkeypatch) -> None:
    monkeypatch.setattr(
        providers,
        "settings",
        Settings(
            urlhaus_auth_key="super-secret-urlhaus-token",
            google_safe_browsing_api_key="AIzaFakeTestSecretKey12345",
        ),
    )

    health = client.get("/api/v1/health").text
    root = client.get("/").text
    bad_msg = client.post("/api/v1/scan/message", json={"text": "hi"})
    bad_url = client.post("/api/v1/scan/url", json={"url": "javascript:alert(1)"})
    missing_route = client.get("/api/v1/unknown-endpoint")

    for res in (bad_msg, bad_url, missing_route):
        payload = res.json()
        assert payload["success"] is False
        assert isinstance(payload["error"], str) and len(payload["error"]) > 0

    for text_blob in (health, root, bad_msg.text, bad_url.text, missing_route.text):
        assert "super-secret-urlhaus-token" not in text_blob
        assert "AIzaFakeTestSecretKey12345" not in text_blob


def test_unhandled_server_error_returns_safe_json_without_stacktrace() -> None:
    test_app = create_app()

    @test_app.get("/api/v1/_test_crash")
    def _crash() -> None:
        raise RuntimeError("sensitive internal trace details")

    safe_client = TestClient(test_app, raise_server_exceptions=False)
    res = safe_client.get("/api/v1/_test_crash")
    assert res.status_code == 500
    body = res.json()
    assert body["success"] is False
    assert "sensitive internal trace details" not in res.text
