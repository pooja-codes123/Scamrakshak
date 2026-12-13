"""
External Threat Intelligence lookups for ScamRakshak (URLhaus & optional Google Safe Browsing).

Defense-in-depth guarantees:
- Sanitize URLs before outbound transmission (strip credentials/fragments/tracking,
  redact sensitive query values).
- Never transmit private, reserved, obfuscated-internal, or invalid URLs externally.
- Send Google Safe Browsing API key via X-Goog-Api-Key header rather than query string.
"""

from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import settings
from app.schemas.responses import ThreatIntelEntry
from app.threat_intelligence.url_analyzer import (
    UnsafeUrlError,
    is_private_or_reserved_url,
    sanitize_url_for_threat_intel,
)

URLHAUS_LOOKUP_ENDPOINT = "https://urlhaus-api.abuse.ch/v1/url/"
GOOGLE_SAFE_BROWSING_ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"


@dataclass(frozen=True)
class ProviderLookupResult:
    provider: str
    status: str
    detail: Optional[str] = None


def _prepare_safe_lookup_url(url: str) -> Optional[str]:
    if is_private_or_reserved_url(url):
        return None
    try:
        sanitized, _ = sanitize_url_for_threat_intel(url)
        return sanitized
    except UnsafeUrlError:
        return None


def query_urlhaus(url: str, timeout: float) -> ProviderLookupResult:
    if not settings.urlhaus_enabled:
        return ProviderLookupResult(
            provider="URLhaus (abuse.ch)",
            status="not_configured",
            detail="Disabled via configuration.",
        )

    safe_url = _prepare_safe_lookup_url(url)
    if safe_url is None:
        return ProviderLookupResult(
            provider="URLhaus (abuse.ch)",
            status="unavailable",
            detail="External lookup skipped for local, private, or unsafe address.",
        )

    headers: dict[str, str] = {}
    if settings.urlhaus_auth_key:
        headers["Auth-Key"] = settings.urlhaus_auth_key

    try:
        with httpx.Client(timeout=timeout, follow_redirects=False) as client:
            response = client.post(URLHAUS_LOOKUP_ENDPOINT, data={"url": safe_url}, headers=headers)

        if response.status_code in {401, 403}:
            return ProviderLookupResult(
                provider="URLhaus (abuse.ch)",
                status="unavailable",
                detail="URLhaus API key required or unauthorized.",
            )
        if response.status_code != 200:
            return ProviderLookupResult(
                provider="URLhaus (abuse.ch)",
                status="unavailable",
                detail=f"URLhaus returned HTTP {response.status_code}.",
            )

        payload = response.json()
        query_status = str(payload.get("query_status") or "").lower()
        if query_status == "ok":
            threat = payload.get("threat") or "malware/phishing"
            return ProviderLookupResult(
                provider="URLhaus (abuse.ch)",
                status="matched_malicious",
                detail=f"Listed in URLhaus ({threat}).",
            )
        if query_status in {"no_results", "not_found"}:
            return ProviderLookupResult(
                provider="URLhaus (abuse.ch)",
                status="no_match",
                detail="Not currently listed in URLhaus.",
            )
        return ProviderLookupResult(
            provider="URLhaus (abuse.ch)",
            status="unavailable",
            detail="URLhaus returned an unrecognized status.",
        )
    except httpx.TimeoutException:
        return ProviderLookupResult(
            provider="URLhaus (abuse.ch)",
            status="timeout",
            detail="URLhaus lookup timed out.",
        )
    except Exception:
        return ProviderLookupResult(
            provider="URLhaus (abuse.ch)",
            status="unavailable",
            detail="URLhaus lookup could not be completed.",
        )


def query_google_safe_browsing(url: str, timeout: float) -> ProviderLookupResult:
    api_key = settings.google_safe_browsing_api_key
    if not api_key:
        return ProviderLookupResult(
            provider="Google Safe Browsing",
            status="not_configured",
            detail="No API key configured.",
        )

    safe_url = _prepare_safe_lookup_url(url)
    if safe_url is None:
        return ProviderLookupResult(
            provider="Google Safe Browsing",
            status="unavailable",
            detail="External lookup skipped for local, private, or unsafe address.",
        )

    body = {
        "client": {"clientId": "scamrakshak", "clientVersion": settings.app_version},
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION",
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": safe_url}],
        },
    }

    try:
        with httpx.Client(timeout=timeout, follow_redirects=False) as client:
            response = client.post(
                GOOGLE_SAFE_BROWSING_ENDPOINT,
                headers={"X-Goog-Api-Key": api_key},
                json=body,
            )

        if response.status_code != 200:
            return ProviderLookupResult(
                provider="Google Safe Browsing",
                status="unavailable",
                detail=f"Safe Browsing returned HTTP {response.status_code}.",
            )
        payload = response.json()
        matches = payload.get("matches")
        if isinstance(matches, list) and len(matches) > 0:
            return ProviderLookupResult(
                provider="Google Safe Browsing",
                status="matched_malicious",
                detail="Flagged by Google Safe Browsing.",
            )
        return ProviderLookupResult(
            provider="Google Safe Browsing",
            status="no_match",
            detail="No threat match reported by Google Safe Browsing.",
        )
    except httpx.TimeoutException:
        return ProviderLookupResult(
            provider="Google Safe Browsing",
            status="timeout",
            detail="Google Safe Browsing lookup timed out.",
        )
    except Exception:
        return ProviderLookupResult(
            provider="Google Safe Browsing",
            status="unavailable",
            detail="Google Safe Browsing lookup could not be completed.",
        )


def check_threat_intelligence(
    normalized_url: str,
    is_private_host: bool = False,
) -> list[ProviderLookupResult]:
    if is_private_host or is_private_or_reserved_url(normalized_url):
        results = [
            ProviderLookupResult(
                provider="URLhaus (abuse.ch)",
                status="unavailable",
                detail="External lookup skipped for local/private address.",
            )
        ]
        if settings.google_safe_browsing_api_key:
            results.append(
                ProviderLookupResult(
                    provider="Google Safe Browsing",
                    status="unavailable",
                    detail="External lookup skipped for local/private address.",
                )
            )
        else:
            results.append(
                ProviderLookupResult(
                    provider="Google Safe Browsing",
                    status="not_configured",
                    detail="No API key configured.",
                )
            )
        return results

    safe_url = _prepare_safe_lookup_url(normalized_url)
    if safe_url is None:
        return [
            ProviderLookupResult(
                provider="URLhaus (abuse.ch)",
                status="unavailable",
                detail="External lookup skipped for unsafe or malformed URL.",
            )
        ]

    timeout = settings.threat_intel_timeout_seconds
    results = [query_urlhaus(safe_url, timeout=timeout)]
    if settings.google_safe_browsing_api_key:
        results.append(query_google_safe_browsing(safe_url, timeout=timeout))
    else:
        results.append(
            ProviderLookupResult(
                provider="Google Safe Browsing",
                status="not_configured",
                detail="No API key configured.",
            )
        )
    return results


def to_schema_entries(results: list[ProviderLookupResult]) -> list[ThreatIntelEntry]:
    return [
        ThreatIntelEntry(
            provider=item.provider,
            status=f"{item.status} ({item.detail})" if item.detail else item.status,
        )
        for item in results
    ]