
"""
Tesseract OCR wrapper for ScamRakshak.
"""

from dataclasses import dataclass
import os
from pathlib import Path
import platform
import re
import shutil
import tempfile
from typing import Optional

from PIL import Image, ImageOps, ImageStat
import pytesseract
from pytesseract import TesseractError, TesseractNotFoundError

from app.config import settings
from app.ocr.image_validator import ValidatedImage, temporary_safe_image_file

LANG_CODE_MAP: dict[str, str] = {"en": "eng", "hi": "hin", "gu": "guj"}

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
BUNDLED_TESSERACT_LINUX_X64 = BACKEND_ROOT / "bin" / "tesseract-linux-x86_64"
BUNDLED_TESSDATA_DIR = BACKEND_ROOT / "tessdata"
_TMP_BUNDLED_TESSERACT_NAME = "scamrakshak_tesseract_5_5_5"

# Default Windows installation path.
WINDOWS_TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

MIN_OCR_WIDTH = 900
MAX_OCR_DIMENSION = 2000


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


def _is_linux_x86_64() -> bool:
    return (
        platform.system() == "Linux"
        and platform.machine().lower() in {"x86_64", "amd64"}
    )


def _ensure_executable_binary(binary_path: Path) -> Optional[str]:
    if not binary_path.is_file():
        return None

    if os.access(binary_path, os.X_OK):
        return str(binary_path)

    tmp_dir = Path(tempfile.gettempdir())
    tmp_bin = tmp_dir / _TMP_BUNDLED_TESSERACT_NAME
    expected_size = binary_path.stat().st_size

    if (
        tmp_bin.is_file()
        and tmp_bin.stat().st_size == expected_size
        and os.access(tmp_bin, os.X_OK)
    ):
        return str(tmp_bin)

    stage_path: Optional[Path] = None

    try:
        with tempfile.NamedTemporaryFile(
            prefix="scamrakshak_tesseract_stage_",
            dir=tmp_dir,
            delete=False,
        ) as stage_file:
            stage_path = Path(stage_file.name)

            with binary_path.open("rb") as src_file:
                shutil.copyfileobj(src_file, stage_file)

        os.chmod(stage_path, 0o755)
        os.replace(stage_path, tmp_bin)

        return str(tmp_bin)

    except OSError:
        if stage_path is not None and stage_path.exists():
            try:
                stage_path.unlink()
            except OSError:
                pass

        return None


def _is_bundled_command(cmd: str) -> bool:
    resolved_name = Path(cmd).name

    return (
        cmd == str(BUNDLED_TESSERACT_LINUX_X64)
        or resolved_name == _TMP_BUNDLED_TESSERACT_NAME
    )


def _resolve_tesseract_cmd() -> Optional[str]:
    # 1. Explicit environment/configuration setting.
    configured_cmd = getattr(settings, "tesseract_cmd", None)

    if configured_cmd:
        cleaned = configured_cmd.strip().strip('"').strip("'")

        if cleaned:
            resolved = shutil.which(cleaned)

            if resolved:
                return resolved

            if Path(cleaned).is_file():
                return cleaned

    # 2. Search system PATH.
    which_path = shutil.which("tesseract")

    if which_path:
        return which_path

    # 3. Check common installation locations.
    common_paths = (
        Path("/usr/bin/tesseract"),
        Path("/usr/local/bin/tesseract"),
        Path("/opt/homebrew/bin/tesseract"),
        Path("/app/.apt/usr/bin/tesseract"),
        WINDOWS_TESSERACT_PATH,
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
    )

    for candidate in common_paths:
        if candidate.is_file():
            return str(candidate)

    # 4. Check bundled Linux binary.
    if _is_linux_x86_64() and BUNDLED_TESSERACT_LINUX_X64.is_file():
        return _ensure_executable_binary(BUNDLED_TESSERACT_LINUX_X64)

    return None


def _apply_bundled_tessdata_env(cmd: str) -> None:
    if _is_bundled_command(cmd) and BUNDLED_TESSDATA_DIR.is_dir():
        os.environ["TESSDATA_PREFIX"] = str(BUNDLED_TESSDATA_DIR)


def _build_tessdata_config() -> str:
    apt_tess_root = Path("/app/.apt/usr/share/tesseract-ocr")

    if apt_tess_root.is_dir():
        for candidate in sorted(apt_tess_root.glob("*/tessdata")):
            if candidate.is_dir():
                return f'--tessdata-dir "{candidate}"'

    return ""


def _configure_tesseract() -> str:
    cmd = _resolve_tesseract_cmd()

    if not cmd:
        raise OcrUnavailableError(
            "OCR engine (Tesseract) is not installed or not found on PATH on this server.",
            status_code=503,
        )

    pytesseract.pytesseract.tesseract_cmd = cmd
    _apply_bundled_tessdata_env(cmd)

    return cmd


def check_ocr_availability() -> dict[str, object]:
    cmd = _resolve_tesseract_cmd()

    if not cmd:
        return {"available": False, "installed_languages": []}

    pytesseract.pytesseract.tesseract_cmd = cmd
    _apply_bundled_tessdata_env(cmd)

    tess_config = _build_tessdata_config()

    try:
        langs = pytesseract.get_languages(config=tess_config)
        supported = set(LANG_CODE_MAP.values())
        has_supported = bool(set(langs) & supported)

        return {
            "available": has_supported,
            "installed_languages": langs,
        }

    except Exception:
        return {"available": False, "installed_languages": []}


def _select_tesseract_languages(
    requested_language: str,
    installed_langs: list[str],
) -> tuple[str, list[str]]:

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

    selected = [
        code
        for code in ("eng", "hin", "guj")
        if code in installed_set
    ]

    if not selected:
        raise OcrLanguageMissingError(
            "No supported Tesseract OCR language packs (eng/hin/guj) are installed.",
            status_code=503,
        )

    return "+".join(selected), selected


def _preprocess_for_ocr(image: Image.Image) -> Image.Image:
    gray = ImageOps.grayscale(image)

    mean_luma = ImageStat.Stat(gray).mean[0]

    if mean_luma < 110:
        gray = ImageOps.invert(gray)

    contrasted = ImageOps.autocontrast(gray, cutoff=1)
    width, height = contrasted.size

    longest_side = max(width, height)

    if longest_side > MAX_OCR_DIMENSION:
        ratio = MAX_OCR_DIMENSION / float(longest_side)

        new_size = (
            max(1, int(round(width * ratio))),
            max(1, int(round(height * ratio))),
        )

        contrasted = contrasted.resize(
            new_size,
            Image.Resampling.LANCZOS,
        )

    elif width < MIN_OCR_WIDTH and longest_side < MAX_OCR_DIMENSION:
        scale = min(
            2.0,
            MIN_OCR_WIDTH / float(max(1, width)),
            MAX_OCR_DIMENSION / float(max(1, longest_side)),
        )

        if scale > 1.05:
            new_size = (
                max(1, int(round(width * scale))),
                max(1, int(round(height * scale))),
            )

            contrasted = contrasted.resize(
                new_size,
                Image.Resampling.BICUBIC,
            )

    return ImageOps.expand(contrasted, border=16, fill=255)


def _clean_ocr_text(raw_text: str) -> str:
    if not raw_text:
        return ""

    cleaned = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]",
        "",
        raw_text,
    )

    cleaned = "\n".join(
        line.rstrip()
        for line in cleaned.splitlines()
    )

    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

    return cleaned.strip()


def extract_text_from_image(
    validated_image: ValidatedImage,
    requested_language: str = "auto",
) -> OcrExtractionResult:

    _configure_tesseract()
    tess_config = _build_tessdata_config()

    try:
        installed_langs = pytesseract.get_languages(
            config=tess_config
        )

    except TesseractNotFoundError as exc:
        raise OcrUnavailableError(
            "OCR engine (Tesseract) could not be launched on this server.",
            status_code=503,
        ) from exc

    except TesseractError as exc:
        raise OcrUnavailableError(
            "OCR engine failed while checking installed language data.",
            status_code=503,
        ) from exc

    lang_spec, langs_used = _select_tesseract_languages(
        requested_language,
        installed_langs,
    )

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

                raw_text = pytesseract.image_to_string(
                    clean_img,
                    lang=lang_spec,
                    config=tess_config,
                    timeout=15,
                )

    except TesseractNotFoundError as exc:
        raise OcrUnavailableError(
            "OCR engine (Tesseract) is not available on this server.",
            status_code=503,
        ) from exc

    except TesseractError as exc:
        raise OcrUnavailableError(
            "OCR engine failed to process the uploaded image.",
            status_code=503,
        ) from exc

    except RuntimeError as exc:
        raise OcrUnavailableError(
            "OCR processing timed out while reading the screenshot.",
            status_code=504,
        ) from exc

    cleaned_text = _clean_ocr_text(raw_text or "")

    ocr_status = (
        "completed"
        if cleaned_text
        else "no_text_detected"
    )

    missing_optional = [
        code
        for code in ("hin", "guj")
        if code not in set(installed_langs)
    ]

    if missing_optional:
        limitations = (
            f"OCR used installed language pack(s): {', '.join(langs_used)}. "
            f"Optional pack(s) not installed on server: {', '.join(missing_optional)}."
        )
    else:
        limitations = (
            f"OCR used installed language pack(s): {', '.join(langs_used)}."
        )

    return OcrExtractionResult(
        extracted_text=cleaned_text,
        ocr_status=ocr_status,
        languages_used=langs_used,
        installed_languages=installed_langs,
        limitations=limitations,
    )
