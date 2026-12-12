"""Automated tests for ScamRakshak Step 1: Backend Foundation."""

from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest

from app.config import settings
from app.main import app
from app.schemas import MessageScanRequest, MessageScanResponse, ScreenshotScanResponse, UrlScanRequest, UrlScanResponse

client = TestClient(app)


def test_health_endpoint_returns_200_and_expected_fields() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["status"] == "healthy"
    assert data["application_name"] == settings.app_name
    assert data["version"] == settings.app_version
    assert data["model_status"] in {"loaded", "not_loaded"}
    assert isinstance(data["services"], dict)
    assert data["services"]["api"] == "available"


def test_app_root_and_openapi_docs_load() -> None:
    assert client.get("/").status_code == 200
    assert client.get("/docs").status_code == 200
    openapi_res = client.get("/openapi.json")
    assert openapi_res.status_code == 200
    schema = openapi_res.json()
    assert "/api/v1/health" in schema["paths"]
    assert "/api/v1/scan/message" in schema["paths"]
    assert "/api/v1/scan/image" in schema["paths"]
    assert "/api/v1/scan/url" in schema["paths"]


def test_cors_allows_frontend_origin_and_blocks_unknown_origin() -> None:
    allowed_res = client.options(
        "/api/v1/health",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )
    assert allowed_res.status_code == 200
    assert allowed_res.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert allowed_res.headers.get("access-control-allow-credentials") == "true"

    blocked_res = client.options(
        "/api/v1/health",
        headers={"Origin": "https://untrusted-site.example", "Access-Control-Request-Method": "GET"},
    )
    assert blocked_res.headers.get("access-control-allow-origin") is None


def test_unknown_route_returns_structured_404_error() -> None:
    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
    assert response.json()["success"] is False


def test_message_request_schema_matches_frontend_contract() -> None:
    valid = MessageScanRequest(text="  Your SBI account will be blocked today. Share OTP.  ", language="en", source="sms")
    assert valid.text == "Your SBI account will be blocked today. Share OTP."
    with pytest.raises(ValidationError):
        MessageScanRequest(text="hi")


def test_url_request_schema_rejects_unsafe_schemes_and_invalid_urls() -> None:
    valid = UrlScanRequest(url="  http://sbi-kyc-update.in/verify  ")
    assert valid.url == "http://sbi-kyc-update.in/verify"
    for unsafe in ("javascript:alert(1)", "data:text/html,<h1>phish</h1>", "file:///etc/passwd", "not-a-valid-domain"):
        with pytest.raises(ValidationError):
            UrlScanRequest(url=unsafe)


def test_response_schemas_validate_frontend_contracts() -> None:
    msg_res = MessageScanResponse(success=True, scan_type="message", text="Share OTP", risk_score=85, risk_level="high")
    assert msg_res.risk_score == 85
    ocr_res = ScreenshotScanResponse(success=True, extracted_text="", ocr_status="no_text_detected")
    assert ocr_res.scan_type == "screenshot"
    url_res = UrlScanResponse(success=True, normalized_url="http://sbi-kyc-update.in/verify", verification_status="suspicious")
    assert url_res.verification_status == "suspicious"
