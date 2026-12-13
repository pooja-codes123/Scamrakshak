"""URL analysis service for ScamRakshak."""

from app.detection.risk_engine import calculate_risk_assessment, map_score_to_level
from app.schemas.responses import ScanExplanation, UrlScanResponse, UrlVerificationStatus
from app.threat_intelligence.providers import (
    ProviderLookupResult,
    check_threat_intelligence,
    to_schema_entries,
)
from app.threat_intelligence.url_analyzer import analyze_url_statically


def _determine_verdict(
    has_suspicious_static: bool,
    provider_results: list[ProviderLookupResult],
) -> UrlVerificationStatus:
    if any(p.status == "matched_malicious" for p in provider_results):
        return "known_malicious"
    if has_suspicious_static:
        return "suspicious"
    if any(p.status == "no_match" for p in provider_results):
        return "no_known_threat"
    return "unable_to_verify"


def analyze_url(raw_url: str) -> UrlScanResponse:
    static = analyze_url_statically(raw_url)
    provider_results = check_threat_intelligence(
        normalized_url=static.lookup_url,
        is_private_host=static.is_private_or_reserved,
    )
    verdict = _determine_verdict(
        has_suspicious_static=static.has_suspicious_signals,
        provider_results=provider_results,
    )

    evidence_signals: list[dict[str, object]] = []
    if verdict == "known_malicious":
        evidence_signals.append({"verdict": "known_malicious"})
    elif verdict == "suspicious":
        evidence_signals.append({"verdict": "suspicious"})

    shared_assessment = calculate_risk_assessment(
        rule_matches=[],
        ml_prediction=None,
        url_evidence_signals=evidence_signals,
    )
    combined_score = min(100, max(static.heuristic_score, shared_assessment.risk_score))
    if verdict == "known_malicious":
        combined_score = max(combined_score, 85)
    elif verdict == "suspicious":
        combined_score = max(combined_score, 40)

    risk_level = map_score_to_level(combined_score)
    active_providers = [
        p.provider for p in provider_results if p.status in {"matched_malicious", "no_match"}
    ]

    if verdict == "known_malicious":
        summary = "Known malicious URL: Flagged by threat-intelligence records. Do not open this link."
        category = "Known Malicious URL"
    elif verdict == "suspicious":
        summary = "Suspicious URL structure detected. Do not enter credentials or personal details."
        category = "Suspicious URL Pattern"
    elif verdict == "no_known_threat":
        summary = "No known threat matched in checked threat-intelligence lists, but automated checks cannot guarantee a site is safe."
        category = "No Known Threat Match"
    else:
        summary = "Unable to verify this URL against live threat-intelligence feeds right now. Do not treat an unverified link as safe."
        category = "Verification Inconclusive"

    if active_providers:
        sanitization_note = (
            " Credentials, fragments, tracking parameters, and sensitive query values were stripped or redacted before lookup."
            if static.was_sanitized_for_lookup
            else ""
        )
        provider_summary = f"Threat intelligence providers reached: {', '.join(active_providers)}.{sanitization_note}"
    else:
        provider_summary = "External threat-intelligence lookup was unavailable or unconfigured; verdict relies on static URL inspection."

    explanation = ScanExplanation(
        rule_explanation=f"Static inspection examined '{static.hostname}' ({len(static.indicators)} signal(s) recorded) without opening or fetching the destination.",
        ai_explanation=provider_summary,
        summary=summary,
    )

    if verdict in {"known_malicious", "suspicious"}:
        recommendations = [
            "Do not open this link or enter any banking password, OTP, or UPI PIN.",
            "Preserve the message or screenshot containing this link as evidence.",
            "If you need to check an account or KYC status, open your official bank app or type the official website address yourself.",
            "If you already clicked the link or lost money, call helpline 1930 and report at https://cybercrime.gov.in/.",
        ]
    else:
        recommendations = [
            "Even when no threat match is found, verify the sender before opening unexpected links.",
            "Never enter OTPs, UPI PINs, or passwords on links received via SMS or WhatsApp.",
            "Type official bank or government website addresses directly into your browser.",
        ]

    limitations = (
        "ScamRakshak inspects URL structure statically and checks configured threat-intelligence feeds "
        "without visiting the destination website. Newly created phishing pages may not appear in threat lists yet, "
        "and an unverified link must never be assumed safe."
    )

    return UrlScanResponse(
        success=True,
        original_url=static.original_url,
        normalized_url=static.normalized_url,
        hostname=static.hostname,
        verification_status=verdict,
        risk_score=combined_score,
        risk_level=risk_level,
        category=category,
        summary=summary,
        url_indicators=static.indicators,
        threat_intel=to_schema_entries(provider_results),
        explanation=explanation,
        safety_recommendations=recommendations,
        model_status={
            "url_static_analyzer": "active",
            "threat_intel_checked": active_providers,
            "destination_fetched": False,
            "lookup_url_sanitized": True,
            "credentials_or_params_redacted": static.was_sanitized_for_lookup,
        },
        limitations=limitations,
    )