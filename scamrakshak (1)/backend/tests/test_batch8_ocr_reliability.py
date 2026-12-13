"""Batch 8 regression tests: transparent PNG handling, 25MP cap, EXIF rotation, upscaling, and HI/GU OCR."""

import io

from fastapi.testclient import TestClient
from PIL import Image, ImageStat

from app.main import app
from app.ocr import image_validator, tesseract_ocr

client = TestClient(app)


def _png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_transparent_rgba_png_composites_onto_white_background() -> None:
    # Transparent background (alpha=0) with black text pixels (0, 0, 0, 255)
    rgba = Image.new("RGBA", (200, 100), color=(0, 0, 0, 0))
    for x in range(40, 80):
        rgba.putpixel((x, 50), (0, 0, 0, 255))

    validated = image_validator.validate_image_bytes(_png_bytes(rgba), "image/png")
    assert validated.image.getpixel((0, 0)) == (255, 255, 255)
    assert validated.image.getpixel((50, 50)) == (0, 0, 0)


def test_strict_25_megapixel_limit_rejects_oversized_dimensions() -> None:
    # 5001 * 5001 = 25,010,001 > 25,000,000 pixels (tiny compressed PNG file size)
    huge_dim = Image.new("1", (5001, 5001), color=1)
    res = client.post(
        "/api/v1/scan/image",
        files={"file": ("bomb.png", _png_bytes(huge_dim), "image/png")},
        data={"language": "en"},
    )
    assert res.status_code == 400
    body = res.json()
    assert body["success"] is False
    assert "25-megapixel" in body["error"]


def test_exif_orientation_transposes_jpeg_safely() -> None:
    img = Image.new("RGB", (120, 60), color=(240, 240, 240))
    exif = Image.Exif()
    exif[274] = 6  # Orientation: Rotate 90 CW (width/height swap to 60x120)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif.tobytes())

    validated = image_validator.validate_image_bytes(buf.getvalue(), "image/jpeg")
    assert (validated.width, validated.height) == (60, 120)


def test_preprocess_upscales_mid_width_screenshots_without_exceeding_cap() -> None:
    mid = Image.new("RGB", (600, 300), color=(250, 250, 250))
    processed = tesseract_ocr._preprocess_for_ocr(mid)
    # 600 * 1.5 = 900 + 32 border = 932
    assert processed.size[0] >= 900
    assert max(processed.size) <= tesseract_ocr.MAX_OCR_DIMENSION + 32
    assert ImageStat.Stat(processed).mean[0] > 240


def test_hindi_and_gujarati_ocr_integration_and_localized_no_text_handling(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: "/usr/bin/tesseract")
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "get_languages",
        lambda config="": ["eng", "hin", "guj"],
    )

    # 1. Hindi scam OCR
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="hin", timeout=15: "आपका बैंक खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें और ओटीपी बताएं।",
    )
    hi_res = client.post(
        "/api/v1/scan/image",
        files={"file": ("hi.png", _png_bytes(Image.new("RGB", (200, 100), (255, 255, 255))), "image/png")},
        data={"language": "hi"},
    )
    assert hi_res.status_code == 200
    hi_body = hi_res.json()
    assert hi_body["ocr_status"] == "completed"
    assert hi_body["ocr_languages_used"] == ["hin"]
    assert hi_body["detected_language"] == "hi"
    assert hi_body["risk_level"] == "high"
    assert hi_body["model_status"]["ml_status"] == "skipped_non_latin"

    # 2. Gujarati scam OCR
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="guj", timeout=15: "તમારું બેંક ખાતું આજે બંધ થઈ જશે. તરત જ KYC અપડેટ કરો અને ઓટીપી આપો.",
    )
    gu_res = client.post(
        "/api/v1/scan/image",
        files={"file": ("gu.png", _png_bytes(Image.new("RGB", (200, 100), (255, 255, 255))), "image/png")},
        data={"language": "gu"},
    )
    assert gu_res.status_code == 200
    gu_body = gu_res.json()
    assert gu_body["ocr_status"] == "completed"
    assert gu_body["ocr_languages_used"] == ["guj"]
    assert gu_body["detected_language"] == "gu"
    assert gu_body["risk_level"] == "high"
    assert gu_body["model_status"]["ml_status"] == "skipped_non_latin"

    # 3. Empty OCR localized in Hindi and Gujarati without fabricated risk score
    monkeypatch.setattr(
        tesseract_ocr.pytesseract,
        "image_to_string",
        lambda img, lang="hin", timeout=15: "  \n ",
    )
    empty_hi = client.post(
        "/api/v1/scan/image",
        files={"file": ("blank.png", _png_bytes(Image.new("RGB", (200, 100), (255, 255, 255))), "image/png")},
        data={"language": "hi"},
    )
    assert empty_hi.status_code == 200
    empty_body = empty_hi.json()
    assert empty_body["ocr_status"] == "no_text_detected"
    assert empty_body["risk_score"] is None
    assert empty_body["risk_level"] is None
    assert empty_body["language"] == "hi"
    assert "स्क्रीनशॉट" in empty_body["summary"]


def test_tesseract_engine_error_returns_structured_503_without_internal_details(monkeypatch) -> None:
    monkeypatch.setattr(tesseract_ocr, "_resolve_tesseract_cmd", lambda: "/usr/bin/tesseract")
    monkeypatch.setattr(tesseract_ocr.pytesseract, "get_languages", lambda config="": ["eng"])

    def _raise_tess_err(*args, **kwargs):
        raise tesseract_ocr.TesseractError(1, "secret internal stderr trace")

    monkeypatch.setattr(tesseract_ocr.pytesseract, "image_to_string", _raise_tess_err)

    res = client.post(
        "/api/v1/scan/image",
        files={"file": ("err.png", _png_bytes(Image.new("RGB", (200, 100), (255, 255, 255))), "image/png")},
        data={"language": "en"},
    )
    assert res.status_code == 503
    assert res.json()["success"] is False
    assert "secret internal stderr trace" not in res.text