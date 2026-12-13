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
import warnings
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


def _to_rgb_white_bg(image: Image.Image) -> Image.Image:
    """Composite alpha-transparent screenshots onto white so dark text remains readable."""
    if image.mode in {"RGBA", "LA"} or (
        image.mode == "P" and "transparency" in image.info
    ):
        rgba = image.convert("RGBA")
        white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(white_bg, rgba).convert("RGB")
    return image.convert("RGB")


def validate_image_bytes(
    raw_bytes: bytes, declared_content_type: str | None = None
) -> ValidatedImage:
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
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw_bytes)) as probe:
                detected_format = (probe.format or "").upper()
                if detected_format not in ALLOWED_PILLOW_FORMATS:
                    raise ImageValidationError(
                        "Unsupported image content. Only real PNG, JPG, and WebP images are allowed.",
                        status_code=415,
                    )
                if probe.width < 1 or probe.height < 1:
                    raise ImageValidationError(
                        "The uploaded image has invalid dimensions.",
                        status_code=400,
                    )
                if probe.width * probe.height > MAX_SAFE_IMAGE_PIXELS:
                    raise ImageValidationError(
                        "Uploaded image dimensions exceed the 25-megapixel safety limit.",
                        status_code=400,
                    )
                probe.verify()
    except ImageValidationError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ImageValidationError(
            "Uploaded image dimensions exceed the 25-megapixel safety limit.",
            status_code=400,
        ) from exc
    except UnidentifiedImageError as exc:
        raise ImageValidationError(
            "Unsupported or unrecognized file content. Please upload a real PNG, JPG, or WebP screenshot.",
            status_code=415,
        ) from exc
    except (
        OSError,
        ValueError,
        SyntaxError,
        EOFError,
        zlib.error,
        struct.error,
    ) as exc:
        raise ImageValidationError(
            "The uploaded image appears corrupted or unreadable.",
            status_code=400,
        ) from exc

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw_bytes)) as decoded:
                decoded.load()
                oriented = ImageOps.exif_transpose(decoded)
                rgb_image = _to_rgb_white_bg(oriented)
                width, height = rgb_image.size
                if width < 1 or height < 1 or width * height > MAX_SAFE_IMAGE_PIXELS:
                    raise ImageValidationError(
                        "Uploaded image dimensions exceed the 25-megapixel safety limit.",
                        status_code=400,
                    )
    except ImageValidationError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ImageValidationError(
            "Uploaded image dimensions exceed the 25-megapixel safety limit.",
            status_code=400,
        ) from exc
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        SyntaxError,
        EOFError,
        zlib.error,
        struct.error,
    ) as exc:
        raise ImageValidationError(
            "The uploaded image could not be decoded safely.",
            status_code=400,
        ) from exc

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
        with tempfile.NamedTemporaryFile(
            prefix="scamrakshak_ocr_", suffix=".png", delete=False
        ) as tmp:
            tmp_path = Path(tmp.name)
        validated.image.save(tmp_path, format="PNG")
        yield tmp_path
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                os.unlink(tmp_path)
            except OSError:
                pass