"""Batch 3 tests: security headers, JSON size limit, rate limiting, and privacy-safe logging."""

import logging

from fastapi.testclient import TestClient

from app.main import app, create_app


def test_security_headers_and_no_store_on_api_routes() -> None:
    client = TestClient(app)
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("referrer-policy") == "no-referrer"
    assert res.headers.get("cache-control") == "no-store"


def test_oversized_json_payload_returns_413() -> None:
    isolated_app = create_app(max_json_body_bytes=1024)
    client = TestClient(isolated_app)

    huge_text = "A" * 2048
    res = client.post(
        "/api/v1/scan/message",
        json={"text": huge_text, "language": "en", "source": "sms"},
        headers={"Origin": "http://localhost:3000"},
    )
    assert res.status_code == 413
    body = res.json()
    assert body["success"] is False
    assert res.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_rate_limiter_enforces_429_with_cors_and_retry_after() -> None:
    isolated_app = create_app(rate_limit_requests=3, rate_limit_window_seconds=60)
    client = TestClient(isolated_app)

    for _ in range(3):
        ok = client.post(
            "/api/v1/scan/message",
            json={"text": "Hey, are we meeting at 4 pm?", "language": "en", "source": "whatsapp"},
        )
        assert ok.status_code == 200

    blocked = client.post(
        "/api/v1/scan/message",
        json={"text": "Hey, are we meeting at 4 pm?", "language": "en", "source": "whatsapp"},
        headers={"Origin": "http://localhost:3000"},
    )
    assert blocked.status_code == 429
    assert blocked.json()["success"] is False
    assert "Retry-After" in blocked.headers
    assert blocked.headers.get("access-control-allow-origin") == "http://localhost:3000"

    # Health endpoint should remain accessible even if scan endpoints are throttled
    assert client.get("/api/v1/health").status_code == 200


def test_privacy_safe_logging_never_logs_user_message_or_url(caplog) -> None:
    client = TestClient(app)
    secret_text = "UNIQUE_SENSITIVE_MSG_XYZ_998877 Share OTP now"
    secret_url = "https://private-secret-token-url.example/reset?token=abc123"

    with caplog.at_level(logging.INFO, logger="scamrakshak"):
        client.post(
            "/api/v1/scan/message",
            json={"text": secret_text, "language": "en", "source": "sms"},
        )
        client.post("/api/v1/scan/url", json={"url": secret_url})

    joined_logs = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "scan_event" in joined_logs
    assert "UNIQUE_SENSITIVE_MSG_XYZ_998877" not in joined_logs
    assert "private-secret-token-url.example" not in joined_logs
    assert "abc123" not in joined_logs