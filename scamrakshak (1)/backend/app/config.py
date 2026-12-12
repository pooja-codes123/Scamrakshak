"""
Application configuration loaded from environment variables.

Uses python-dotenv to read backend/.env during local development without
hardcoding secrets or exposing internal configuration over the API.
"""

from dataclasses import dataclass, field
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_ROOT / ".env")


def _parse_origins(raw_origins: str | None) -> list[str]:
    """Parse a comma-separated list of CORS origins, rejecting wildcards."""
    default_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    if not raw_origins:
        return default_origins

    origins = [
        origin.strip().rstrip("/")
        for origin in raw_origins.split(",")
        if origin.strip() and origin.strip() != "*"
    ]
    return origins or default_origins


def _parse_bool(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_float(value: str | None, default: float) -> float:
    if not value:
        return default
    try:
        parsed = float(value)
        return parsed if parsed > 0 else default
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Immutable settings container for ScamRakshak backend."""

    app_name: str = field(default_factory=lambda: os.getenv("APP_NAME", "ScamRakshak"))
    app_version: str = field(default_factory=lambda: os.getenv("APP_VERSION", "1.0.0"))
    environment: str = field(default_factory=lambda: os.getenv("ENVIRONMENT", "development"))
    api_v1_prefix: str = "/api/v1"
    allowed_origins: list[str] = field(
        default_factory=lambda: _parse_origins(os.getenv("ALLOWED_ORIGINS"))
    )
    allow_credentials: bool = True

    tesseract_cmd: str = field(default_factory=lambda: os.getenv("TESSERACT_CMD", "").strip())
    urlhaus_enabled: bool = field(
        default_factory=lambda: _parse_bool(os.getenv("URLHAUS_ENABLED"), default=True)
    )
    urlhaus_auth_key: str = field(
        default_factory=lambda: os.getenv("URLHAUS_AUTH_KEY", "").strip()
    )
    google_safe_browsing_api_key: str = field(
        default_factory=lambda: os.getenv("GOOGLE_SAFE_BROWSING_API_KEY", "").strip()
    )
    threat_intel_timeout_seconds: float = field(
        default_factory=lambda: _parse_float(os.getenv("THREAT_INTEL_TIMEOUT_SECONDS"), default=6.0)
    )


settings = Settings()
