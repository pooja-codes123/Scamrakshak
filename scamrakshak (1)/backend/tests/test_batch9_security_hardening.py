"""Batch 9 regression tests: proxy-header anti-spoofing, CORS wildcard rejection, streaming size caps, and error scrubbing."""

from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.config import _parse_origins
from app.main import create_app
from app.security import extract_client_ip, parse_trusted_proxy_networks


def test_x_forwarded_for_spoofing_ignored_by_default() -> None:
    isolated = create_app(
        rate_limit_requests=2,
        rate_limit_window_seconds=60,
        trust_proxy_headers=False,
    )
    client = TestClient(isolated)

    # Rotating X-Forwarded-For must NOT bypass rate limiting when proxy headers are untrusted
    for idx in range(2):
        ok = client.post(
            "/api/v1/scan/message",
            json={"text": "Hey, meeting at 5 pm today?", "language": "en", "source": "sms"},
            headers={"X-Forwarded-For": f"198.51.100.{idx + 10}"},
        )
        assert ok.status_code == 200

    blocked = client.post(
        "/api/v1/scan/message",
        json={"text": "Hey, meeting at 5 pm today?", "language": "en", "source": "sms"},
        headers={"X-Forwarded-For": "198.51.100.99"},
    )
    assert blocked.status_code == 429


def test_trusted_proxy_right_to_left_ip_extraction_blocks_client_spoof() -> None:
    trusted = parse_trusted_proxy_networks(("127.0.0.0/8", "10.0.0.0/8"))

    # Untrusted direct peer -> X-Forwarded-For is ignored
    untrusted_req = SimpleNamespace(
        client=SimpleNamespace(host="198.51.100.5"),
        headers={"x-forwarded-for": "1.2.3.4"},
    )
    assert (
        extract_client_ip(
            untrusted_req, trust_proxy_headers=True, trusted_networks=trusted
        )
        == "198.51.100.5"
    )

    # Trusted proxy peer -> rightmost untrusted hop wins over client-spoofed leftmost IP
    proxied_req = SimpleNamespace(
        client=SimpleNamespace(host="10.0.0.8"),
        headers={"x-forwarded-for": "9.9.9.9, 203.0.113.42, 10.0.0.2"},
    )
    assert (
        extract_client_ip(
            proxied_req, trust_proxy_headers=True, trusted_networks=trusted
        )
        == "203.0.113.42"
    )


def test_cors_parser_rejects_partial_wildcards_and_non_http_schemes() -> None:
    parsed = _parse_origins(
        "*, https://*.vercel.app, javascript:alert(1), https://scamrakshak.vercel.app/, http://localhost:3000"
    )
    assert parsed == ["https://scamrakshak.vercel.app", "http://localhost:3000"]


def test_chunked_oversized_json_without_content_length_and_invalid_content_length() -> None:
    isolated = create_app(max_json_body_bytes=1024)
    client = TestClient(isolated)

    # Streaming / chunked generator omits Content-Length
    def oversized_chunks():
        yield b'{"text": "'
        yield b"A" * 1500
        yield b'", "language": "en", "source": "sms"}'

    chunked_res = client.post(
        "/api/v1/scan/message",
        content=oversized_chunks(),
        headers={
            "Content-Type": "application/json",
            "Origin": "http://localhost:3000",
        },
    )
    assert chunked_res.status_code == 413
    assert chunked_res.json()["success"] is False
    assert chunked_res.headers.get("access-control-allow-origin") == "http://localhost:3000"

    bad_len = client.post(
        "/api/v1/scan/message",
        content=b'{"text":"hello"}',
        headers={"Content-Type": "application/json", "Content-Length": "abc"},
    )
    assert bad_len.status_code == 400
    assert bad_len.json()["success"] is False


def test_validation_error_scrubs_raw_user_input_and_sets_no_cache_headers() -> None:
    client = TestClient(create_app())
    secret_input = "SENSITIVE_DRAFT_999"
    res = client.post(
        "/api/v1/scan/message",
        json={"text": "hi", "extra": secret_input},
    )
    assert res.status_code == 422
    assert res.headers.get("cache-control") == "no-store"
    assert res.headers.get("pragma") == "no-cache"
    for err in res.json().get("detail", []):
        assert "input" not in err
    assert secret_input not in res.text