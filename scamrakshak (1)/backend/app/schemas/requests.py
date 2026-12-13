"""
Pydantic request schemas aligned with the ScamRakshak React frontend.
"""

import ipaddress
import re
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator

MIN_MESSAGE_LENGTH = 5
MAX_MESSAGE_LENGTH = 5000
MAX_URL_LENGTH = 2048

ALLOWED_IMAGE_TYPES: tuple[str, ...] = (
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/webp",
)
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB

LanguageCode = Literal["auto", "en", "hi", "gu"]
MessageSource = Literal["whatsapp", "sms", "email", "other", "screenshot"]

_UNSAFE_SCHEME_PATTERN = re.compile(r"^(javascript|data|vbscript|file):", re.IGNORECASE)


def _is_valid_host(hostname: str) -> bool:
    if not hostname:
        return False
    if hostname == "localhost":
        return True
    if re.fullmatch(r"\d+", hostname) and int(hostname, 10) <= 0xFFFFFFFF:
        return True
    if re.fullmatch(r"0x[0-9a-f]+", hostname, re.IGNORECASE) and int(hostname, 16) <= 0xFFFFFFFF:
        return True
    try:
        ipaddress.ip_address(hostname.strip("[]"))
        return True
    except ValueError:
        pass

    stripped = hostname.rstrip(".")
    if not stripped or stripped.startswith(".") or ".." in stripped:
        return False
    return "." in stripped


class MessageScanRequest(BaseModel):
    """Request payload for POST /api/v1/scan/message."""

    text: str = Field(
        ...,
        min_length=MIN_MESSAGE_LENGTH,
        max_length=MAX_MESSAGE_LENGTH,
        description=(
            "Suspicious message text (SMS, WhatsApp, email, or edited OCR text). "
            "Must be between 5 and 5000 non-whitespace characters."
        ),
    )
    language: LanguageCode = Field(
        default="auto",
        description="Requested analysis language ('auto', 'en', 'hi', or 'gu').",
    )
    source: MessageSource = Field(
        default="other",
        description="Channel where the message was received.",
    )

    @field_validator("text", mode="before")
    @classmethod
    def strip_and_check_text(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Message text must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message text cannot be empty or whitespace only.")
        if len(cleaned) < MIN_MESSAGE_LENGTH:
            raise ValueError(
                f"Message text must contain at least {MIN_MESSAGE_LENGTH} characters."
            )
        if len(cleaned) > MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"Message text cannot exceed {MAX_MESSAGE_LENGTH} characters."
            )
        return cleaned


class ImageScanOptions(BaseModel):
    """Form metadata for POST /api/v1/scan/image."""

    language: LanguageCode = Field(
        default="auto",
        description="Optional OCR and explanation language ('auto', 'en', 'hi', or 'gu').",
    )


class UrlScanRequest(BaseModel):
    """Request payload for POST /api/v1/scan/url."""

    url: str = Field(
        ...,
        min_length=3,
        max_length=MAX_URL_LENGTH,
        description="Suspicious website URL to inspect statically without opening it.",
    )

    @field_validator("url", mode="before")
    @classmethod
    def validate_safe_url(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("URL must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("URL cannot be empty.")
        if len(cleaned) > MAX_URL_LENGTH:
            raise ValueError(f"URL cannot exceed {MAX_URL_LENGTH} characters.")
        if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
            raise ValueError("URL cannot contain spaces or control characters.")
        if _UNSAFE_SCHEME_PATTERN.match(cleaned):
            raise ValueError(
                "Unsafe URL scheme (javascript:, data:, vbscript:, file:) is not allowed."
            )

        candidate = (
            cleaned
            if re.match(r"^[a-z]+://", cleaned, re.IGNORECASE)
            else f"http://{cleaned}"
        )
        try:
            parsed = urlparse(candidate)
            hostname = parsed.hostname or ""
            _ = parsed.port
        except ValueError as exc:
            raise ValueError("Please provide a valid web address.") from exc

        if not _is_valid_host(hostname):
            raise ValueError(
                "Please provide a valid web address with a domain or IP host."
            )
        return cleaned