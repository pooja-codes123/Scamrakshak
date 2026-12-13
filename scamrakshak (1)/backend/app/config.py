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

DEFAULT_TRUSTED_PROXY_IPS: tuple[str, ...] = (
    "127.0.0.0/8",
    "::1/128",
    "10.0.0.0/8",
    "172.16.0.0/12",
    "192.168.0.0/16",
    "100.64.0.0/10",
)


def _parse_origins(raw_origins: str | None) -> list[str]:
    """Parse a comma-separated list of exact http(s) CORS origins, rejecting wildcards."""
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

    origins: list[str] = []
    for raw in raw_origins.split(","):
        cleaned = raw.strip().rstrip("/")
        if not cleaned or "*" in cleaned:
            continue
        if cleaned.startswith(("http://", "https://")):
            origins.append(cleaned)
    return origins or default_origins


def _parse_csv_tuple(raw_value: str | None, default: tuple[str, ...]) -> tuple[str, ...]:
    if not raw_value:
        return default
    items = tuple(part.strip() for part in raw_value.split(",") if part.strip())
    return items or default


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


def _parse_int(value: str | None, default: int, minimum: int = 1) -> int:
    if not value:
        return default
    try:
        parsed = int(value)
        return parsed if parsed >= minimum else default
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Immutable settings container for ScamRakshak backend."""

    app_name: str = field(default_factory=lambda: os.getenv("APP_NAME", "ScamRakshak"))
    app_version: str = field(default_factory=lambda: os.getenv("APP_VERSION", "1.0.0"))
    environment: str = field(default_factory=lambda: os.getenv("ENVIRONMENT", "development"))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO").upper())
    api_v1_prefix: str = "/api/v1"
    allowed_origins: list[str] = field(
        default_factory=lambda: _parse_origins(os.getenv("ALLOWED_ORIGINS"))
    )
    allow_credentials: bool = True

    rate_limit_enabled: bool = field(
        default_factory=lambda: _parse_bool(os.getenv("RATE_LIMIT_ENABLED"), default=True)
    )
    rate_limit_requests: int = field(
        default_factory=lambda: _parse_int(os.getenv("RATE_LIMIT_REQUESTS"), default=60, minimum=1)
    )
    rate_limit_window_seconds: int = field(
        default_factory=lambda: _parse_int(
            os.getenv("RATE_LIMIT_WINDOW_SECONDS"), default=60, minimum=1
        )
    )
    trust_proxy_headers: bool = field(
        default_factory=lambda: _parse_bool(os.getenv("TRUST_PROXY_HEADERS"), default=False)
    )
    trusted_proxy_ips: tuple[str, ...] = field(
        default_factory=lambda: _parse_csv_tuple(
            os.getenv("TRUSTED_PROXY_IPS"), DEFAULT_TRUSTED_PROXY_IPS
        )
    )
    max_json_body_bytes: int = field(
        default_factory=lambda: _parse_int(
            os.getenv("MAX_JSON_BODY_BYTES"), default=65536, minimum=1024
        )
    )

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