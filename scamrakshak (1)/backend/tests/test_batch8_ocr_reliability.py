
"""Batch 5 tests: OCR preprocessing (downscaling, dark-mode inversion), symbol noise, and timeouts."""

import io

from fastapi.testclient import TestClient
from PIL import Image, ImageStat

from app.main import app
from app.ocr import tesseract_ocr

client = TestClient(app)


def _png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_preprocess_downscales_oversized_screenshots_and_adds_border() -> None:
    huge = Image.new("RGB", (2600, 4000), color=(245, 245, 245))
    processed = tesseract_ocr._preprocess_for_ocr(huge)

    # Longest side 2000 + 16px*2 border = 2032 max
    assert max(processed.size) <= tesseract_ocr.MAX_OCR_DIMENSION + 32


def test_preprocess_inverts_dark_mode_screenshots() -> None:
    dark = Image.new("RGB", (400, 200), color=(20, 24, 22))
    processed = tesseract_ocr._preprocess_for_ocr(dark)

    mean_after = ImageStat.Stat(processed).mean[0]
    assert mean_after > 200


def test_symbol_noise_only_ocr_returns_no_text_detected_without_score(monkeypatch) -> None:
    monkeypatch.setattr(
        tesseract_ocr,
        "_resolve_tesseract_cmd",
        lambda: "/usr/bin/tesseract",
    )
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "get_languages",
        lambda config="": ["eng"],
    )
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="eng", config="", timeout=15: " | -- . \n",
    )

    res = client.post(
        "/api/v1/scan/image",
        files={
            "file": (
                "noise.png",
                _png_bytes(Image.new("RGB", (200, 100), (255, 255, 255))),
                "image/png",
            )
        },
        data={"language": "auto"},
    )

    assert res.status_code == 200
    body = res.json()
    assert body["ocr_status"] == "no_text_detected"
    assert body["risk_score"] is None
    assert body["risk_level"] is None


def test_ocr_timeout_returns_structured_504(monkeypatch) -> None:
    monkeypatch.setattr(
        tesseract_ocr,
        "_resolve_tesseract_cmd",
        lambda: "/usr/bin/tesseract",
    )
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "get_languages",
        lambda config="": ["eng"],
    )

    def _raise_timeout(*args, **kwargs):
        raise RuntimeError("Tesseract process timeout")

    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        _raise_timeout,
    )

    res = client.post(
        "/api/v1/scan/image",
        files={
            "file": (
                "slow.png",
                _png_bytes(Image.new("RGB", (200, 100), (255, 255, 255))),
                "image/png",
            )
        },
        data={"language": "en"},
    )

    assert res.status_code == 504
    assert res.json()["success"] is False
