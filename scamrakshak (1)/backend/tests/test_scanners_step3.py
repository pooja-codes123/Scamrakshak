"""
Automated tests for ScamRakshak Step 3: Complete Scanners (Message, Screenshot OCR, URL).

Uses FastAPI TestClient and monkeypatched mocks for external OCR / threat-intel
services so the test suite never requires live internet access or system binaries.
"""

import io
from pathlib import Path
import tempfile

from fastapi.testclient import TestClient
import httpx
from PIL import Image

from app.main import app
from app.ocr import tesseract_ocr
from app.schemas.requests import MAX_IMAGE_BYTES
from app.threat_intelligence import providers

client = TestClient(app)


def _make_png_bytes(width: int = 120, height: int = 60) -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color=(255, 255, 255))
    img.save(buf, format="PNG")
    return buf.getvalue()


# ---------------------------------------------------------------------------
# 1. Message Scanner Tests (POST /api/v1/scan/message)
# ---------------------------------------------------------------------------


def test_message_scanner_english_hindi_gujarati_hinglish_and_invalid() -> None:
    cases = [
        ("en", "Your SBI account will be blocked today. Update KYC and share OTP.", "high"),
        ("hi", "प्रिय ग्राहक, आपका बैंक खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें और ओटीपी बताएं।", "high"),
        ("gu", "પ્રિય ગ્રાહક, તમારું બેંક ખાતું આજે બંધ થઈ જશે. તરત KYC અપડેટ કરો અને ઓટીપી આપો.", "high"),
        ("auto", "Aapka bank khata aaj band ho jayega. Turant KYC update karo aur OTP batao.", "high"),
        ("en", "Hey, let us meet at 4 pm near the library for study group.", "low"),
    ]
    for lang, text, expected_level in cases:
        res = client.post(
            "/api/v1/scan/message",
            json={"text": text, "language": lang, "source": "whatsapp"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["success"] is True
        assert body["risk_level"] == expected_level

    invalid = client.post(
        "/api/v1/scan/message",
        json={"text": "   ", "language": "auto", "source": "sms"},
    )
    assert invalid.status_code == 422
    assert invalid.json()["success"] is False


# ---------------------------------------------------------------------------
# 2. Screenshot OCR Scanner Tests (POST /api/v1/scan/image)
# ---------------------------------------------------------------------------


def test_image_scanner_rejects_unsupported_oversized_and_corrupted_files() -> None:
    # 1. Spoofed non-image bytes with PNG filename & MIME type
    fake_png = client.post(
        "/api/v1/scan/image",
        files={"file": ("evil.png", b"not actually a png image", "image/png")},
        data={"language": "auto"},
    )
    assert fake_png.status_code == 415
    assert fake_png.json()["success"] is False

    # 2. Unsupported MIME type
    txt_upload = client.post(
        "/api/v1/scan/image",
        files={"file": ("notes.txt", b"hello world", "text/plain")},
        data={"language": "auto"},
    )
    assert txt_upload.status_code == 415
    assert txt_upload.json()["success"] is False

    # 3. Corrupted truncated PNG & corrupted IDAT chunk checksum
    valid_png = _make_png_bytes()
    truncated = valid_png[:24]
    corrupted = client.post(
        "/api/v1/scan/image",
        files={"file": ("broken.png", truncated, "image/png")},
        data={"language": "auto"},
    )
    assert corrupted.status_code == 400
    assert corrupted.json()["success"] is False

    idat_idx = valid_png.find(b"IDAT")
    assert idat_idx != -1
    corrupt_idat = valid_png[: idat_idx + 12] + b"\xff\x00\xff\x00" + valid_png[idat_idx + 16 :]
    corrupted_chunk = client.post(
        "/api/v1/scan/image",
        files={"file": ("corrupt_idat.png", corrupt_idat, "image/png")},
        data={"language": "auto"},
    )
    assert corrupted_chunk.status_code == 400
    assert corrupted_chunk.json()["success"] is False

    # 4. Oversized payload (> 10 MB)
    oversized_bytes = b"0" * (MAX_IMAGE_BYTES + 10)
    oversized = client.post(
        "/api/v1/scan/image",
        files={"file": ("huge.png", oversized_bytes, "image/png")},
        data={"language": "auto"},
    )
    assert oversized.status_code == 413
    assert oversized.json()["success"] is False


def test_image_scanner_reports_ocr_unavailable_without_fake_results(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: None)

    res = client.post(
        "/api/v1/scan/image",
        files={"file": ("shot.png", _make_png_bytes(), "image/png")},
        data={"language": "auto"},
    )
    assert res.status_code == 503
    body = res.json()
    assert body["success"] is False
    assert "Tesseract" in body["error"]


def test_image_scanner_reports_missing_language_data(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: "/usr/bin/tesseract")
    monkeypatch.setattr(tesseract_ocr.pytesseract, "get_languages", lambda config="": ["eng"])

    res = client.post(
        "/api/v1/scan/image",
        files={"file": ("shot.png", _make_png_bytes(), "image/png")},
        data={"language": "gu"},
    )
    assert res.status_code == 503
    body = res.json()
    assert body["success"] is False
    assert "guj" in body["error"]


def test_image_scanner_ocr_to_detection_integration_and_temp_cleanup(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: "/usr/bin/tesseract")
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "get_languages",
        lambda config="": ["eng", "hin", "guj"],
    )
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="eng", timeout=15: (
            "Dear customer, your SBI account will be blocked today. "
            "Update KYC at sbi-kyc-update.in/verify and share the OTP."
        ),
    )

    tmp_dir = Path(tempfile.gettempdir())
    before_tmp = set(tmp_dir.glob("scamrakshak_ocr_*"))

    res = client.post(
        "/api/v1/scan/image",
        files={"file": ("scam_shot.png", _make_png_bytes(), "image/png")},
        data={"language": "auto"},
    )

    after_tmp = set(tmp_dir.glob("scamrakshak_ocr_*"))
    assert after_tmp == before_tmp  # Guaranteed temporary file cleanup

    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["scan_type"] == "screenshot"
    assert body["ocr_status"] == "completed"
    assert "share the OTP" in body["extracted_text"]
    assert body["risk_score"] >= 70
    assert body["risk_level"] == "high"
    assert len(body["highlighted_phrases"]) >= 1


def test_image_scanner_handles_empty_ocr_honestly_without_inventing_score(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: "/usr/bin/tesseract")
    monkeypatch.setattr(tesseract_ocr.pytesseract, "get_languages", lambda config="": ["eng"])
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="eng", timeout=15: "   \n  ",
    )

    res = client.post(
        "/api/v1/scan/image",
        files={"file": ("blank.png", _make_png_bytes(), "image/png")},
        data={"language": "en"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["ocr_status"] == "no_text_detected"
    assert body["extracted_text"] == ""
    assert body["risk_score"] is None
    assert body["risk_level"] is None


# ---------------------------------------------------------------------------
# 3. URL Scanner Tests (POST /api/v1/scan/url) & Security Guarantees
# ---------------------------------------------------------------------------


def test_url_scanner_rejects_invalid_and_unsafe_schemes() -> None:
    for bad_url in (
        "",
        "javascript:alert(1)",
        "file:///etc/passwd",
        "data:text/html,<script>alert(1)</script>",
        "ftp://example.com/file.zip",
        "not-a-domain",
    ):
        res = client.post("/api/v1/scan/url", json={"url": bad_url})
        assert res.status_code == 422
        assert res.json()["success"] is False


def test_url_scanner_detects_ip_shortener_lookalike_and_never_fetches_target(monkeypatch) -> None:
    called_endpoints: list[str] = []

    class FakeResponse:
        def __init__(self, status_code: int, payload: dict) -> None:
            self.status_code = status_code
            self._payload = payload

        def json(self) -> dict:
            return self._payload

    class FakeHttpxClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def post(self, url: str, **kwargs):
            called_endpoints.append(url)
            return FakeResponse(200, {"query_status": "no_results"})

        def get(self, url: str, **kwargs):
            raise AssertionError(f"GET must NEVER be called on target URL: {url}")

    monkeypatch.setattr(providers.httpx, "Client", FakeHttpxClient)

    # 1. IP-based hostname
    ip_res = client.post("/api/v1/scan/url", json={"url": "http://185.23.77.10/login"})
    assert ip_res.status_code == 200
    ip_body = ip_res.json()
    assert ip_body["verification_status"] == "suspicious"
    assert ip_body["hostname"] == "185.23.77.10"

    # 2. URL shortener
    short_res = client.post("/api/v1/scan/url", json={"url": "https://bit.ly/3xKyc9"})
    assert short_res.status_code == 200
    assert short_res.json()["verification_status"] == "suspicious"

    # 3. Lookalike Indian bank KYC domain
    lookalike_res = client.post("/api/v1/scan/url", json={"url": "http://sbi-kyc-update.in/verify"})
    assert lookalike_res.status_code == 200
    assert lookalike_res.json()["verification_status"] == "suspicious"

    # 4. Valid official HTTPS URL with clean threat-intel response
    clean_res = client.post("/api/v1/scan/url", json={"url": "https://www.irctc.co.in"})
    assert clean_res.status_code == 200
    clean_body = clean_res.json()
    assert clean_body["verification_status"] == "no_known_threat"
    assert clean_body["model_status"]["destination_fetched"] is False

    # Verify outbound HTTP ONLY ever targeted URLhaus API, never submitted URLs
    assert all(ep == providers.URLHAUS_LOOKUP_ENDPOINT for ep in called_endpoints)


def test_url_scanner_blocks_private_metadata_hosts_from_external_lookup(monkeypatch) -> None:
    def fail_if_called(*args, **kwargs):
        raise AssertionError("External lookup should not run for local/metadata addresses")

    monkeypatch.setattr(providers.httpx, "Client", fail_if_called)

    res = client.post("/api/v1/scan/url", json={"url": "http://169.254.169.254/latest/meta-data/"})
    assert res.status_code == 200
    body = res.json()
    assert body["verification_status"] == "suspicious"
    assert any("Internal / Reserved Host" in ind["label"] for ind in body["url_indicators"])


def test_url_scanner_known_malicious_via_mocked_urlhaus(monkeypatch) -> None:
    class FakeResponse:
        status_code = 200

        def json(self) -> dict:
            return {"query_status": "ok", "threat": "malware_download"}

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url: str, **kwargs):
            return FakeResponse()

    monkeypatch.setattr(providers.httpx, "Client", FakeClient)

    res = client.post("/api/v1/scan/url", json={"url": "https://example-malware-test.invalid/payload"})
    assert res.status_code == 200
    body = res.json()
    assert body["verification_status"] == "known_malicious"
    assert body["risk_level"] == "high"
    assert body["risk_score"] >= 70


def test_url_scanner_handles_threat_intel_unavailable_and_timeout_honestly(monkeypatch) -> None:
    class TimeoutClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url: str, **kwargs):
            raise httpx.TimeoutException("Timed out")

    monkeypatch.setattr(providers.httpx, "Client", TimeoutClient)

    res = client.post("/api/v1/scan/url", json={"url": "https://www.irctc.co.in"})
    assert res.status_code == 200
    body = res.json()
    # Must NEVER claim no_known_threat when threat intel timed out / unavailable
    assert body["verification_status"] == "unable_to_verify"
    assert any("timeout" in entry["status"].lower() for entry in body["threat_intel"])
