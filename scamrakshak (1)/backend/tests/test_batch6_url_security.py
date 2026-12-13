"""Batch 6 tests: URL host:port parsing, obfuscated IPs, IPv6-mapped SSRF guards, and phishing traits."""

from fastapi.testclient import TestClient

from app.main import app
from app.threat_intelligence import providers
from app.threat_intelligence.url_analyzer import analyze_url_statically

client = TestClient(app)


def test_host_with_port_without_scheme_parses_cleanly() -> None:
    parsed = analyze_url_statically("example.com:8080/verify")
    assert parsed.scheme == "http"
    assert parsed.hostname == "example.com"
    assert parsed.port == 8080
    assert parsed.has_suspicious_signals is True


def test_obfuscated_decimal_hex_octal_and_ipv6_mapped_ips_block_external_lookup(monkeypatch) -> None:
    def fail_if_called(*args, **kwargs):
        raise AssertionError("External lookup must never run for obfuscated internal/metadata IPs")

    monkeypatch.setattr(providers.httpx, "Client", fail_if_called)

    # 2130706433 == 127.0.0.1, 0x7f000001 == 127.0.0.1, 0177.0.0.1 == 127.0.0.1,
    # [::ffff:169.254.169.254] == IPv4-mapped AWS/GCP metadata address
    for url in (
        "http://2130706433/admin",
        "http://0x7f000001/login",
        "http://0177.0.0.1/status",
        "http://[::ffff:169.254.169.254]/latest/meta-data/",
    ):
        res = client.post("/api/v1/scan/url", json={"url": url})
        assert res.status_code == 200
        body = res.json()
        assert body["verification_status"] == "suspicious"
        assert body["model_status"]["destination_fetched"] is False


def test_nested_redirect_parameter_and_backslash_authority_flagged() -> None:
    backslash = analyze_url_statically("http://sbi.co.in\\@evil.example/login")
    assert backslash.has_suspicious_signals is True
    assert any("Backslash" in ind.label for ind in backslash.indicators)

    redirect = analyze_url_statically("https://example.in/auth?next=http://phish.example/steal")
    assert redirect.has_suspicious_signals is True
    assert any("Nested Redirect" in ind.label for ind in redirect.indicators)