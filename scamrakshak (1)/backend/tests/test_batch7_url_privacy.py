"""Batch 7 regression tests: URL credential stripping, query redaction, SSRF guards, and provider error handling."""

import logging

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import app
from app.threat_intelligence import providers
from app.threat_intelligence.url_analyzer import (
    analyze_url_statically,
    sanitize_url_for_threat_intel,
)

client = TestClient(app)


def test_credentials_and_fragments_stripped_from_external_lookups(monkeypatch) -> None:
    transmitted_urlhaus: list[str] = []
    transmitted_gsb: list[dict] = []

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

    class SpyClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, endpoint: str, **kwargs):
            if endpoint == providers.URLHAUS_LOOKUP_ENDPOINT:
                transmitted_urlhaus.append(kwargs["data"]["url"])
                return FakeResp(200, {"query_status": "no_results"})
            if endpoint == providers.GOOGLE_SAFE_BROWSING_ENDPOINT:
                assert "params" not in kwargs
                assert kwargs["headers"]["X-Goog-Api-Key"] == "test-gsb-key"
                transmitted_gsb.append(kwargs["json"])
                return FakeResp(200, {})
            raise AssertionError(f"Unexpected endpoint: {endpoint}")

    monkeypatch.setattr(providers.httpx, "Client", SpyClient)

    submitted = "https://alice:SuperSecretPass99@example.com/login#access_token=fragSecret"
    res = client.post("/api/v1/scan/url", json={"url": submitted})
    assert res.status_code == 200
    body = res.json()

    assert body["verification_status"] == "suspicious"
    assert body["original_url"] == submitted
    assert "alice" not in body["normalized_url"]
    assert "SuperSecretPass99" not in body["normalized_url"]
    assert body["model_status"]["destination_fetched"] is False
    assert body["model_status"]["lookup_url_sanitized"] is True
    assert body["model_status"]["credentials_or_params_redacted"] is True

    assert transmitted_urlhaus == ["https://example.com/login"]
    gsb_urls = [entry["url"] for entry in transmitted_gsb[0]["threatInfo"]["threatEntries"]]
    assert gsb_urls == ["https://example.com/login"]


def test_sensitive_query_params_redacted_and_tracking_params_dropped(monkeypatch) -> None:
    transmitted: list[str] = []

    class FakeResp:
        status_code = 200

        def json(self) -> dict:
            return {"query_status": "no_results"}

    class SpyClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, endpoint: str, **kwargs):
            transmitted.append(kwargs["data"]["url"])
            return FakeResp()

    monkeypatch.setattr(providers.httpx, "Client", SpyClient)

    raw = (
        "https://example.com/reset"
        "?token=tok_secret_123&otp=994411&email=victim@example.org"
        "&utm_source=whatsapp&utm_campaign=spring&fbclid=fb_click_123"
        "&page=help"
    )
    res = client.post("/api/v1/scan/url", json={"url": raw})
    assert res.status_code == 200

    assert len(transmitted) == 1
    sent = transmitted[0]
    assert sent == "https://example.com/reset?token=REDACTED&otp=REDACTED&email=REDACTED&page=help"
    for secret in ("tok_secret_123", "994411", "victim@example.org", "utm_source", "fbclid", "fb_click_123"):
        assert secret not in sent


def test_nested_redirect_params_sanitized_recursively() -> None:
    raw = (
        "https://example.in/auth?"
        "next=https://u:pw@bank.example/cb?api_key=k999&utm_medium=sms&gclid=g1"
    )
    static = analyze_url_statically(raw)
    assert static.original_url == raw
    assert any("Nested Redirect" in ind.label for ind in static.indicators)
    assert static.was_sanitized_for_lookup is True
    assert "pw" not in static.lookup_url
    assert "k999" not in static.lookup_url
    assert "gclid" not in static.lookup_url


def test_direct_provider_calls_sanitize_and_block_private_cgnat_ssrf(monkeypatch) -> None:
    def fail_if_called(*args, **kwargs):
        raise AssertionError("External lookup must not run for private, CGNAT, or invalid URLs")

    monkeypatch.setattr(providers.httpx, "Client", fail_if_called)

    for private_target in (
        "http://127.0.0.1/admin",
        "http://100.64.0.1/internal",
        "http://[::1]/status",
        "http://localhost.localdomain/health",
        "javascript:alert(1)",
    ):
        res_uh = providers.query_urlhaus(private_target, timeout=2.0)
        assert res_uh.status == "unavailable"
        results = providers.check_threat_intelligence(private_target)
        assert all(r.status != "no_match" and r.status != "matched_malicious" for r in results)

    sent_direct: list[str] = []

    class FakeResp:
        status_code = 200

        def json(self) -> dict:
            return {"query_status": "no_results"}

    class SpyClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, endpoint: str, **kwargs):
            sent_direct.append(kwargs["data"]["url"])
            return FakeResp()

    monkeypatch.setattr(providers.httpx, "Client", SpyClient)
    providers.query_urlhaus("https://bob:pass123@example.org/p?password=xyz&utm_source=x", timeout=2.0)
    assert sent_direct == ["https://example.org/p?password=REDACTED"]


def test_malformed_urls_control_chars_and_idn_homographs_handled_safely() -> None:
    for bad in (
        "http://example.com/\x00bad",
        "http://[::1",
        "http://.com",
        "http://a..b/path",
    ):
        res = client.post("/api/v1/scan/url", json={"url": bad})
        assert res.status_code == 422
        assert res.json()["success"] is False

    homograph = analyze_url_statically("https://рaypal.com/login")
    assert homograph.has_suspicious_signals is True
    assert any("Punycode / Internationalized Domain" in ind.label for ind in homograph.indicators)
    assert homograph.lookup_url.startswith("https://xn--")

    sanitized_ipv6, modified = sanitize_url_for_threat_intel("https://u:p@[2001:db8::1]:8443/a#frag")
    assert sanitized_ipv6 == "https://[2001:db8::1]:8443/a"
    assert modified is True


def test_provider_http_and_json_errors_return_unable_to_verify_without_leaking_secrets(monkeypatch) -> None:
    monkeypatch.setattr(
        providers,
        "settings",
        Settings(
            urlhaus_enabled=True,
            urlhaus_auth_key="secret-uh-key",
            google_safe_browsing_api_key="secret-gsb-key",
            threat_intel_timeout_seconds=4.0,
        ),
    )

    class BrokenResp:
        status_code = 502

        def json(self) -> dict:
            raise ValueError("Invalid upstream JSON")

    class BrokenClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, endpoint: str, **kwargs):
            return BrokenResp()

    monkeypatch.setattr(providers.httpx, "Client", BrokenClient)

    res = client.post("/api/v1/scan/url", json={"url": "https://www.irctc.co.in"})
    assert res.status_code == 200
    body = res.json()
    assert body["verification_status"] == "unable_to_verify"
    assert "secret-uh-key" not in res.text
    assert "secret-gsb-key" not in res.text


def test_url_scan_logging_never_logs_credentials_tokens_or_urls(caplog) -> None:
    with caplog.at_level(logging.INFO, logger="scamrakshak"):
        client.post(
            "/api/v1/scan/url",
            json={"url": "https://user99:PassSecret@127.0.0.1/cb?token=secretToken99"},
        )

    joined = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "user99" not in joined
    assert "PassSecret" not in joined
    assert "secretToken99" not in joined
    assert "127.0.0.1" not in joined