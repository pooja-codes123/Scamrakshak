"""
Tesseract OCR wrapper for ScamRakshak.
"""

from dataclasses import dataclass
from pathlib import Path
import shutil
from typing import Optional

from PIL import Image, ImageOps
import pytesseract
from pytesseract import TesseractError, TesseractNotFoundError

from app.config import settings
from app.ocr.image_validator import ValidatedImage, temporary_safe_image_file

LANG_CODE_MAP: dict[str, str] = {"en": "eng", "hi": "hin", "gu": "guj"}


class OcrEngineError(Exception):
    def __init__(self, message: str, status_code: int = 503) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class OcrUnavailableError(OcrEngineError):
    pass


class OcrLanguageMissingError(OcrEngineError):
    pass


@dataclass(frozen=True)
class OcrExtractionResult:
    extracted_text: str
    ocr_status: str
    languages_used: list[str]
    installed_languages: list[str]
    limitations: str


def _resolve_tesseract_cmd() -> Optional[str]:
    if settings.tesseract_cmd:
        return settings.tesseract_cmd
    which_path = shutil.which("tesseract")
    if which_path:
        return which_path
    windows_default = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if windows_default.exists():
        return str(windows_default)
    return None


def _configure_tesseract() -> str:
    cmd = _resolve_tesseract_cmd()
    if not cmd:
        raise OcrUnavailableError(
            "OCR engine (Tesseract) is not installed or not found on PATH on this server.",
            status_code=503,
        )
    pytesseract.pytesseract.tesseract_cmd = cmd
    return cmd


def check_ocr_availability() -> dict[str, object]:
    cmd = _resolve_tesseract_cmd()
    if not cmd:
        return {"available": False, "installed_languages": []}
    pytesseract.pytesseract.tesseract_cmd = cmd
    try:
        langs = pytesseract.get_languages(config="")
        return {"available": True, "installed_languages": langs}
    except Exception:
        return {"available": False, "installed_languages": []}


def _select_tesseract_languages(requested_language: str, installed_langs: list[str]) -> tuple[str, list[str]]:
    installed_set = set(installed_langs)
    req = (requested_language or "auto").strip().lower()
    if req in LANG_CODE_MAP:
        tess_code = LANG_CODE_MAP[req]
        if tess_code not in installed_set:
            raise OcrLanguageMissingError(
                f"Requested OCR language pack '{tess_code}' is not installed on the server.",
                status_code=503,
            )
        return tess_code, [tess_code]
    selected = [code for code in ("eng", "hin", "guj") if code in installed_set]
    if not selected:
        raise OcrLanguageMissingError(
            "No supported Tesseract OCR language packs (eng/hin/guj) are installed.",
            status_code=503,
        )
    return "+".join(selected), selected


def _preprocess_for_ocr(image: Image.Image) -> Image.Image:
    gray = ImageOps.grayscale(image)
    contrasted = ImageOps.autocontrast(gray, cutoff=1)
    width, height = contrasted.size
    if width < 900:
        scale = min(2, max(1, 900 // max(1, width)))
        if scale > 1:
            contrasted = contrasted.resize((width * scale, height * scale), Image.Resampling.BICUBIC)
    return contrasted


def extract_text_from_image(validated_image: ValidatedImage, requested_language: str = "auto") -> OcrExtractionResult:
    _configure_tesseract()
    try:
        installed_langs = pytesseract.get_languages(config="")
    except TesseractNotFoundError as exc:
        raise OcrUnavailableError("OCR engine (Tesseract) could not be launched on this server.", status_code=503) from exc
    except TesseractError as exc:
        raise OcrUnavailableError("OCR engine failed while checking installed language data.", status_code=503) from exc

    lang_spec, langs_used = _select_tesseract_languages(requested_language, installed_langs)
    processed = _preprocess_for_ocr(validated_image.image)
    processed_validated = ValidatedImage(
        image=processed.convert("RGB"),
        detected_format="PNG",
        width=processed.size[0],
        height=processed.size[1],
        size_bytes=validated_image.size_bytes,
    )

    try:
        with temporary_safe_image_file(processed_validated) as tmp_path:
            with Image.open(tmp_path) as clean_img:
                raw_text = pytesseract.image_to_string(clean_img, lang=lang_spec, timeout=15)
    except TesseractNotFoundError as exc:
        raise OcrUnavailableError("OCR engine (Tesseract) is not available on this server.", status_code=503) from exc
    except RuntimeError as exc:
        raise OcrUnavailableError("OCR processing timed out while reading the screenshot.", status_code=504) from exc
    except TesseractError as exc:
        raise OcrUnavailableError("OCR engine failed to process the uploaded image.", status_code=503) from exc

    cleaned_text = (raw_text or "").strip()
    ocr_status = "completed" if cleaned_text else "no_text_detected"
    missing_optional = [code for code in ("hin", "guj") if code not in set(installed_langs)]
    if missing_optional:
        limitations = f"OCR used installed language pack(s): {', '.join(langs_used)}. Optional pack(s) not installed on server: {', '.join(missing_optional)}."
    else:
        limitations = f"OCR used installed language pack(s): {', '.join(langs_used)}."

    return OcrExtractionResult(
        extracted_text=cleaned_text,
        ocr_status=ocr_status,
        languages_used=langs_used,
        installed_languages=installed_langs,
        limitations=limitations,
    )
