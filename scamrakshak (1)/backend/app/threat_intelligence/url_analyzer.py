"""
Safe static URL parser and structural heuristic analyzer for ScamRakshak.
"""

from dataclasses import dataclass
import ipaddress
import re
from urllib.parse import urlparse, urlunparse

from app.schemas.responses import UrlIndicator

ALLOWED_URL_SCHEMES = {"http", "https"}

KNOWN_URL_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy", "is.gd",
    "shorturl.at", "goo.gl", "ow.ly", "tiny.cc", "buff.ly", "rebrand.ly", "short.io",
}

SUSPICIOUS_TLDS = {"tk", "ml", "ga", "cf", "gq", "top", "xyz", "click", "buzz", "work", "zip"}

TRUSTED_INDIAN_BRAND_TOKENS = {
    "sbi", "onlinesbi", "hdfc", "icici", "axis", "kotak", "pnb", "bob", "rbi",
    "npci", "bhim", "upi", "paytm", "phonepe", "gpay", "irctc", "uidai",
    "aadhaar", "epfo", "incometax", "parivahan",
}

OFFICIAL_ALLOWLISTED_DOMAINS = {
    "sbi.co.in", "onlinesbi.sbi", "hdfcbank.com", "icicibank.com", "axisbank.com",
    "kotak.com", "pnbindia.in", "bankofbaroda.in", "rbi.org.in", "npci.org.in",
    "irctc.co.in", "uidai.gov.in", "epfindia.gov.in", "incometax.gov.in", "cybercrime.gov.in",
}

PHISHING_ACTION_TOKENS = {
    "kyc", "verify", "update", "login", "signin", "secure", "refund", "claim",
    "reward", "bonus", "unlock", "unblock", "suspended", "pan", "otp", "support",
}


class UnsafeUrlError(ValueError):
    pass


@dataclass(frozen=True)
class StaticUrlAnalysis:
    original_url: str
    normalized_url: str
    scheme: str
    hostname: str
    port: int | None
    indicators: list[UrlIndicator]
    heuristic_score: int
    has_suspicious_signals: bool
    is_private_or_reserved: bool


def _is_official_domain(hostname: str) -> bool:
    return any(hostname == o or hostname.endswith(f".{o}") for o in OFFICIAL_ALLOWLISTED_DOMAINS)


def _check_ip_literal(hostname: str) -> tuple[bool, bool]:
    cleaned = hostname.strip("[]")
    try:
        ip_obj = ipaddress.ip_address(cleaned)
        is_private = (
            ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local
            or ip_obj.is_reserved or ip_obj.is_multicast or ip_obj.is_unspecified
        )
        return True, is_private
    except ValueError:
        return False, False


def analyze_url_statically(raw_url: str) -> StaticUrlAnalysis:
    cleaned = (raw_url or "").strip()
    if not cleaned:
        raise UnsafeUrlError("Please provide a non-empty website URL.")
    if any(ch.isspace() for ch in cleaned):
        raise UnsafeUrlError("URLs cannot contain whitespace characters.")

    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", cleaned):
        scheme_prefix = cleaned.split(":", 1)[0].lower()
        if scheme_prefix not in ALLOWED_URL_SCHEMES:
            raise UnsafeUrlError(f"Unsupported or unsafe URL scheme '{scheme_prefix}:'. Only http and https are inspected.")
        candidate = cleaned
    else:
        candidate = f"http://{cleaned}"

    try:
        parsed = urlparse(candidate)
    except ValueError as exc:
        raise UnsafeUrlError("The submitted text could not be parsed as a valid URL.") from exc

    scheme = (parsed.scheme or "").lower()
    if scheme not in ALLOWED_URL_SCHEMES:
        raise UnsafeUrlError("Only http and https URLs are supported.")

    hostname = (parsed.hostname or "").lower().rstrip(".")
    if not hostname:
        raise UnsafeUrlError("The URL is missing a valid domain or hostname.")

    is_ip, is_private_ip = _check_ip_literal(hostname)
    if not is_ip and "." not in hostname and hostname != "localhost":
        raise UnsafeUrlError("Please enter a valid web address with a domain name.")

    try:
        port = parsed.port
    except ValueError as exc:
        raise UnsafeUrlError("The URL contains an invalid port number.") from exc

    normalized_url = urlunparse((scheme, parsed.netloc.lower(), parsed.path or "", parsed.params or "", parsed.query or "", ""))

    indicators: list[UrlIndicator] = []
    score = 0

    if scheme != "https":
        indicators.append(UrlIndicator(label="HTTPS Encryption", value="Not using HTTPS (unencrypted http:// link)"))
        score += 14
    else:
        indicators.append(UrlIndicator(label="HTTPS Encryption", value="Uses HTTPS (does not guarantee the site is legitimate)"))

    is_internal_host = is_private_ip or hostname in {"localhost", "metadata.google.internal"} or hostname.endswith((".local", ".internal", ".localhost"))
    if is_internal_host:
        indicators.append(UrlIndicator(label="Internal / Reserved Host", value=f"Points to a local, private, or metadata address ({hostname})"))
        score += 35

    if is_ip:
        indicators.append(UrlIndicator(label="IP-Address Hostname", value=f"Uses raw IP address ({hostname}) instead of a domain name"))
        score += 32

    if parsed.username or parsed.password or "@" in parsed.netloc:
        indicators.append(UrlIndicator(label="Embedded '@' / Userinfo Trick", value="URL uses '@' notation, often used to disguise the real destination domain"))
        score += 38

    if hostname in KNOWN_URL_SHORTENERS or any(hostname.endswith(f".{s}") for s in KNOWN_URL_SHORTENERS):
        indicators.append(UrlIndicator(label="URL Shortener Detected", value=f"Shortened link ({hostname}) hides the final destination website"))
        score += 32

    if "xn--" in hostname:
        indicators.append(UrlIndicator(label="Punycode / Internationalized Domain", value="Uses xn-- encoding which can disguise lookalike characters"))
        score += 24

    labels = [lbl for lbl in hostname.split(".") if lbl]
    effective_labels = labels[1:] if labels and labels[0] == "www" else labels
    # Treat two-part country TLDs (e.g., co.in, gov.in, org.in) as one TLD unit
    two_part_suffix = len(effective_labels) >= 3 and ".".join(effective_labels[-2:]) in {
        "co.in", "gov.in", "org.in", "nic.in", "ac.in", "edu.in", "net.in", "co.uk", "org.uk", "com.au"
    }
    subdomain_depth = len(effective_labels) - (3 if two_part_suffix else 2)
    if not is_ip and not _is_official_domain(hostname) and subdomain_depth >= 2:
        indicators.append(UrlIndicator(label="Deep Subdomain Structure", value=f"Hostname has {len(labels)} dot-separated levels"))
        score += 18

    domain_tokens = set(re.findall(r"[a-z0-9]+", hostname))
    path_tokens = set(re.findall(r"[a-z0-9]+", (parsed.path or "").lower()))
    matched_brands = sorted(domain_tokens & TRUSTED_INDIAN_BRAND_TOKENS)
    matched_actions = sorted((domain_tokens | path_tokens) & PHISHING_ACTION_TOKENS)

    if matched_brands and not _is_official_domain(hostname):
        indicators.append(UrlIndicator(label="Possible Brand Impersonation", value=f"Contains '{', '.join(matched_brands)}' outside known official domains"))
        score += 36
    elif not is_ip and not _is_official_domain(hostname) and len(matched_actions) >= 2:
        indicators.append(UrlIndicator(label="Suspicious Verification Keywords", value=f"Contains phishing-prone keywords: {', '.join(matched_actions[:4])}"))
        score += 22

    if not is_ip and labels and labels[-1] in SUSPICIOUS_TLDS:
        indicators.append(UrlIndicator(label="High-Abuse Top-Level Domain", value=f"Uses '.{labels[-1]}' domain extension frequently seen in throwaway phishing links"))
        score += 16

    if port is not None and port not in {80, 443}:
        indicators.append(UrlIndicator(label="Non-Standard Port", value=f"Specifies port :{port}"))
        score += 15

    if len(normalized_url) > 120:
        indicators.append(UrlIndicator(label="Unusually Long URL", value=f"Length is {len(normalized_url)} characters"))
        score += 10

    warning_signals_present = score >= 18 or (scheme != "https" and score >= 14 and len(matched_actions) >= 1)

    return StaticUrlAnalysis(
        original_url=cleaned,
        normalized_url=normalized_url,
        scheme=scheme,
        hostname=hostname,
        port=port,
        indicators=indicators,
        heuristic_score=min(100, score),
        has_suspicious_signals=warning_signals_present,
        is_private_or_reserved=is_internal_host,
    )
