"""
External Threat Intelligence lookups for ScamRakshak (URLhaus & optional Google Safe Browsing).
"""

from dataclasses import dataclass
from typing import Optional

import httpx

from app.config import settings
from app.schemas.responses import ThreatIntelEntry

URLHAUS_LOOKUP_ENDPOINT = "https://urlhaus-api.abuse.ch/v1/url/"
GOOGLE_SAFE_BROWSING_ENDPOINT = "https://safebrowsing.googleapis.com/v4/threatMatches:find"


@dataclass(frozen=True)
class ProviderLookupResult:
    provider: str
    status: str
    detail: Optional[str] = None


def query_urlhaus(url: str, timeout: float) -> ProviderLookupResult:
    if not settings.urlhaus_enabled:
        return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="not_configured", detail="Disabled via configuration.")

    headers: dict[str, str] = {}
    if settings.urlhaus_auth_key:
        headers["Auth-Key"] = settings.urlhaus_auth_key

    try:
        with httpx.Client(timeout=timeout, follow_redirects=False) as client:
            response = client.post(URLHAUS_LOOKUP_ENDPOINT, data={"url": url}, headers=headers)

        if response.status_code in {401, 403}:
            return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="unavailable", detail="URLhaus API key required or unauthorized.")
        if response.status_code != 200:
            return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="unavailable", detail=f"URLhaus returned HTTP {response.status_code}.")

        payload = response.json()
        query_status = str(payload.get("query_status") or "").lower()
        if query_status == "ok":
            threat = payload.get("threat") or "malware/phishing"
            return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="matched_malicious", detail=f"Listed in URLhaus ({threat}).")
        if query_status in {"no_results", "not_found"}:
            return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="no_match", detail="Not currently listed in URLhaus.")
        return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="unavailable", detail="URLhaus returned an unrecognized status.")
    except httpx.TimeoutException:
        return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="timeout", detail="URLhaus lookup timed out.")
    except Exception:
        return ProviderLookupResult(provider="URLhaus (abuse.ch)", status="unavailable", detail="URLhaus lookup could not be completed.")


def query_google_safe_browsing(url: str, timeout: float) -> ProviderLookupResult:
    api_key = settings.google_safe_browsing_api_key
    if not api_key:
        return ProviderLookupResult(provider="Google Safe Browsing", status="not_configured", detail="No API key configured.")

    body = {
        "client": {"clientId": "scamrakshak", "clientVersion": settings.app_version},
        "threatInfo": {
            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}],
        },
    }

    try:
        with httpx.Client(timeout=timeout, follow_redirects=False) as client:
            response = client.post(GOOGLE_SAFE_BROWSING_ENDPOINT, params={"key": api_key}, json=body)

        if response.status_code != 200:
            return ProviderLookupResult(provider="Google Safe Browsing", status="unavailable", detail=f"Safe Browsing returned HTTP {response.status_code}.")
        payload = response.json()
        matches = payload.get("matches")
        if isinstance(matches, list) and len(matches) > 0:
            return ProviderLookupResult(provider="Google Safe Browsing", status="matched_malicious", detail="Flagged by Google Safe Browsing.")
        return ProviderLookupResult(provider="Google Safe Browsing", status="no_match", detail="No threat match reported by Google Safe Browsing.")
    except httpx.TimeoutException:
        return ProviderLookupResult(provider="Google Safe Browsing", status="timeout", detail="Google Safe Browsing lookup timed out.")
    except Exception:
        return ProviderLookupResult(provider="Google Safe Browsing", status="unavailable", detail="Google Safe Browsing lookup could not be completed.")


def check_threat_intelligence(normalized_url: str, is_private_host: bool = False) -> list[ProviderLookupResult]:
    if is_private_host:
        return [ProviderLookupResult(provider="URLhaus (abuse.ch)", status="unavailable", detail="External lookup skipped for local/private address.")]
    timeout = settings.threat_intel_timeout_seconds
    results = [query_urlhaus(normalized_url, timeout=timeout)]
    if settings.google_safe_browsing_api_key:
        results.append(query_google_safe_browsing(normalized_url, timeout=timeout))
    else:
        results.append(ProviderLookupResult(provider="Google Safe Browsing", status="not_configured", detail="No API key configured."))
    return results


def to_schema_entries(results: list[ProviderLookupResult]) -> list[ThreatIntelEntry]:
    return [
        ThreatIntelEntry(provider=item.provider, status=f"{item.status} ({item.detail})" if item.detail else item.status)
        for item in results
    ]
