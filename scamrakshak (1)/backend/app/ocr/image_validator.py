"""
Safe screenshot validation using Pillow.
"""

from contextlib import contextmanager
from dataclasses import dataclass
import io
import os
from pathlib import Path
import struct
import tempfile
from typing import Iterator
import zlib

from PIL import Image, ImageOps, UnidentifiedImageError

from app.schemas.requests import ALLOWED_IMAGE_TYPES, MAX_IMAGE_BYTES

ALLOWED_PILLOW_FORMATS = {"PNG", "JPEG", "WEBP"}
MAX_SAFE_IMAGE_PIXELS = 25_000_000
Image.MAX_IMAGE_PIXELS = MAX_SAFE_IMAGE_PIXELS


class ImageValidationError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class ValidatedImage:
    image: Image.Image
    detected_format: str
    width: int
    height: int
    size_bytes: int


def validate_image_bytes(raw_bytes: bytes, declared_content_type: str | None = None) -> ValidatedImage:
    if not raw_bytes:
        raise ImageValidationError(
            "Uploaded image file is empty. Please select a valid PNG, JPG, or WebP screenshot.",
            status_code=400,
        )

    size_bytes = len(raw_bytes)
    if size_bytes > MAX_IMAGE_BYTES:
        size_mb = size_bytes / (1024 * 1024)
        raise ImageValidationError(
            f"Uploaded image is {size_mb:.1f} MB, which exceeds the 10 MB limit.",
            status_code=413,
        )

    if declared_content_type:
        cleaned_mime = declared_content_type.split(";")[0].strip().lower()
        if cleaned_mime and cleaned_mime not in ALLOWED_IMAGE_TYPES:
            raise ImageValidationError(
                "Unsupported file type. Please upload a PNG, JPG, or WebP screenshot.",
                status_code=415,
            )

    try:
        with Image.open(io.BytesIO(raw_bytes)) as probe:
            detected_format = (probe.format or "").upper()
            if detected_format not in ALLOWED_PILLOW_FORMATS:
                raise ImageValidationError(
                    "Unsupported image content. Only real PNG, JPG, and WebP images are allowed.",
                    status_code=415,
                )
            probe.verify()
    except ImageValidationError:
        raise
    except UnidentifiedImageError as exc:
        raise ImageValidationError(
            "Unsupported or unrecognized file content. Please upload a real PNG, JPG, or WebP screenshot.",
            status_code=415,
        ) from exc
    except (Image.DecompressionBombError, OSError, ValueError, SyntaxError, EOFError, zlib.error, struct.error) as exc:
        raise ImageValidationError("The uploaded image appears corrupted or unreadable.", status_code=400) from exc

    try:
        with Image.open(io.BytesIO(raw_bytes)) as decoded:
            decoded.load()
            oriented = ImageOps.exif_transpose(decoded)
            rgb_image = oriented.convert("RGB")
            width, height = rgb_image.size
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError, SyntaxError, EOFError, zlib.error, struct.error) as exc:
        raise ImageValidationError("The uploaded image could not be decoded safely.", status_code=400) from exc

    return ValidatedImage(
        image=rgb_image,
        detected_format=detected_format,
        width=width,
        height=height,
        size_bytes=size_bytes,
    )


@contextmanager
def temporary_safe_image_file(validated: ValidatedImage) -> Iterator[Path]:
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix="scamrakshak_ocr_", suffix=".png", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        validated.image.save(tmp_path, format="PNG")
        yield tmp_path
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
