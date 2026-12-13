"""
Safe static URL parser, privacy-preserving lookup sanitizer, and structural
heuristic analyzer for ScamRakshak.
"""

from dataclasses import dataclass
import ipaddress
import re
from urllib.parse import parse_qs, parse_qsl, urlencode, urlparse, urlunparse

from app.schemas.responses import UrlIndicator

ALLOWED_URL_SCHEMES = {"http", "https"}
BLOCKED_NON_HIERARCHICAL_SCHEMES = {
    "javascript",
    "data",
    "vbscript",
    "file",
    "blob",
    "about",
    "mailto",
    "tel",
    "sms",
}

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

REDIRECT_PARAM_KEYS = {
    "url", "next", "redirect", "redirect_uri", "return", "return_to",
    "continue", "dest", "target",
}

TRACKING_QUERY_PARAMS = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "utm_name", "utm_reader", "utm_viz_id", "utm_pubreferrer", "utm_swu",
    "fbclid", "gclid", "gbraid", "wbraid", "dclid", "msclkid", "yclid",
    "mc_cid", "mc_eid", "igshid", "igsh", "_hsenc", "_hsmi", "mkt_tok",
    "vero_id", "oly_enc_id", "oly_anon_id", "_ga", "_gl",
    "ga_source", "ga_medium", "ga_campaign", "ref", "ref_src", "ref_url",
    "referrer", "trk", "si", "spm", "scm", "s_kwcid", "icid", "zanpid",
    "wickedid", "epik", "scid",
}

SENSITIVE_QUERY_PARAMS = {
    "token", "access_token", "refresh_token", "id_token", "auth", "auth_token",
    "authorization", "bearer", "jwt", "apikey", "api_key", "x-api-key", "key",
    "secret", "client_secret", "private_key", "password", "passwd", "pass", "pwd",
    "passcode", "pin", "mpin", "upi_pin", "otp", "cvv", "cvc", "ssn", "aadhaar",
    "aadhar", "pan", "vpa", "upi", "session", "sessionid", "session_id", "sid",
    "jsessionid", "phpsessid", "aspsessionid", "code", "auth_code", "verify_code",
    "verification_code", "reset_token", "reset_code", "signature", "sig", "hmac",
    "nonce", "state", "email", "e-mail", "phone", "mobile", "tel", "account",
    "acct", "account_no", "account_number", "card", "card_no", "card_number",
    "user", "username", "userid", "user_id", "uid", "credential", "credentials",
    "cookie", "csrftoken", "csrf_token", "xsrf",
}

_SENSITIVE_KEY_TOKEN_RE = re.compile(
    r"(?:^|_|-)(?:token|secret|password|passwd|pwd|otp|pin|cvv|apikey|key|session|"
    r"sid|auth|signature|sig|credential|aadhaar|aadhar|card|account|email|phone|"
    r"mobile|reset)(?:$|_|-)",
    re.IGNORECASE,
)
_EMAIL_VALUE_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_JWT_VALUE_RE = re.compile(r"^eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}(?:\.[A-Za-z0-9_-]+)?$")
_HOST_PORT_NO_SCHEME_RE = re.compile(r"^(?:\[[^\]]+\]|[a-zA-Z0-9.-]+):\d{1,5}(?:[/?#]|$)")
_CGNAT_NETWORK = ipaddress.IPv4Network("100.64.0.0/10")

INTERNAL_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "metadata.google.internal",
    "metadata",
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
    lookup_url: str = ""
    was_sanitized_for_lookup: bool = False


def _is_official_domain(hostname: str) -> bool:
    return any(hostname == o or hostname.endswith(f".{o}") for o in OFFICIAL_ALLOWLISTED_DOMAINS)


def _is_ip_private_or_reserved(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None:
        return _is_ip_private_or_reserved(ip_obj.ipv4_mapped)
    if isinstance(ip_obj, ipaddress.IPv4Address) and ip_obj in _CGNAT_NETWORK:
        return True
    return (
        not ip_obj.is_global
        or ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_reserved
        or ip_obj.is_multicast
        or ip_obj.is_unspecified
    )


def _decode_obfuscated_ipv4(hostname: str) -> ipaddress.IPv4Address | None:
    """Detect decimal integer, hex, or octal IPv4 representations."""
    if re.fullmatch(r"\d+", hostname):
        val = int(hostname, 10)
        if 0 <= val <= 0xFFFFFFFF:
            return ipaddress.IPv4Address(val)
        return None

    if re.fullmatch(r"0x[0-9a-f]+", hostname, re.IGNORECASE):
        val = int(hostname, 16)
        if 0 <= val <= 0xFFFFFFFF:
            return ipaddress.IPv4Address(val)
        return None

    parts = hostname.split(".")
    if len(parts) == 4:
        has_hex_or_octal = any(
            p.lower().startswith("0x") or (len(p) > 1 and p.startswith("0") and p.isdigit())
            for p in parts
        )
        if not has_hex_or_octal:
            return None
        octets: list[int] = []
        try:
            for part in parts:
                if part.lower().startswith("0x"):
                    val = int(part, 16)
                elif len(part) > 1 and part.startswith("0") and part.isdigit():
                    val = int(part, 8)
                else:
                    val = int(part, 10)
                if not 0 <= val <= 255:
                    return None
                octets.append(val)
            return ipaddress.IPv4Address(".".join(str(o) for o in octets))
        except ValueError:
            return None

    return None


def _check_ip_literal(hostname: str) -> tuple[bool, bool, bool, str | None]:
    """Return (is_ip, is_private, is_obfuscated, canonical_ip_str)."""
    cleaned = hostname.strip("[]")
    try:
        ip_obj = ipaddress.ip_address(cleaned)
        return True, _is_ip_private_or_reserved(ip_obj), False, str(ip_obj)
    except ValueError:
        obfuscated = _decode_obfuscated_ipv4(cleaned)
        if obfuscated is not None:
            return True, _is_ip_private_or_reserved(obfuscated), True, str(obfuscated)
        return False, False, False, None


def _prepare_candidate_url(cleaned: str) -> str:
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", cleaned):
        scheme_prefix = cleaned.split("://", 1)[0].lower()
        if scheme_prefix not in ALLOWED_URL_SCHEMES:
            raise UnsafeUrlError(
                f"Unsupported or unsafe URL scheme '{scheme_prefix}:'. Only http and https are inspected."
            )
        return cleaned

    if ":" in cleaned:
        prefix = cleaned.split(":", 1)[0].lower()
        if prefix in BLOCKED_NON_HIERARCHICAL_SCHEMES:
            raise UnsafeUrlError(
                f"Unsupported or unsafe URL scheme '{prefix}:'. Only http and https are inspected."
            )
        if _HOST_PORT_NO_SCHEME_RE.match(cleaned):
            return f"http://{cleaned}"
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", cleaned):
            raise UnsafeUrlError(
                f"Unsupported or unsafe URL scheme '{prefix}:'. Only http and https are inspected."
            )

    return f"http://{cleaned}"


def _parse_and_validate_base(raw_url: str):
    cleaned = (raw_url or "").strip()
    if not cleaned:
        raise UnsafeUrlError("Please provide a non-empty website URL.")
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
        raise UnsafeUrlError("URLs cannot contain whitespace or control characters.")

    candidate = _prepare_candidate_url(cleaned)

    try:
        parsed = urlparse(candidate)
        raw_hostname = (parsed.hostname or "").lower().rstrip(".")
        port = parsed.port
    except ValueError as exc:
        raise UnsafeUrlError("The submitted text could not be parsed as a valid URL.") from exc

    scheme = (parsed.scheme or "").lower()
    if scheme not in ALLOWED_URL_SCHEMES:
        raise UnsafeUrlError("Only http and https URLs are supported.")

    if not raw_hostname:
        raise UnsafeUrlError("The URL is missing a valid domain or hostname.")

    has_non_ascii = any(ord(ch) > 127 for ch in raw_hostname)
    if has_non_ascii:
        try:
            ascii_hostname = raw_hostname.encode("idna").decode("ascii").lower()
        except UnicodeError as exc:
            raise UnsafeUrlError("The URL contains an invalid domain name.") from exc
    else:
        ascii_hostname = raw_hostname

    is_ip, is_private_ip, is_obfuscated_ip, canonical_ip = _check_ip_literal(ascii_hostname)
    if not is_ip:
        if ascii_hostname.startswith(".") or ".." in ascii_hostname:
            raise UnsafeUrlError("Please enter a valid web address with a domain name.")
        if ascii_hostname != "localhost" and "." not in ascii_hostname:
            raise UnsafeUrlError("Please enter a valid web address with a domain name.")

    is_internal_host = (
        is_private_ip
        or ascii_hostname in INTERNAL_HOSTNAMES
        or ascii_hostname.endswith((".local", ".internal", ".localhost", ".localdomain"))
    )

    return (
        cleaned,
        parsed,
        scheme,
        ascii_hostname,
        has_non_ascii,
        port,
        is_ip,
        is_private_ip,
        is_obfuscated_ip,
        canonical_ip,
        is_internal_host,
    )


def _build_clean_netloc(scheme: str, ascii_hostname: str, port: int | None) -> str:
    host_part = f"[{ascii_hostname}]" if ":" in ascii_hostname else ascii_hostname
    if port is not None and not (
        (scheme == "http" and port == 80) or (scheme == "https" and port == 443)
    ):
        return f"{host_part}:{port}"
    return host_part


def _is_tracking_param(key: str) -> bool:
    lowered = key.strip().lower()
    if lowered in TRACKING_QUERY_PARAMS:
        return True
    return lowered.startswith(("utm_", "trk_", "hsa_", "_ga_"))


def _is_sensitive_param_key(key: str) -> bool:
    lowered = key.strip().lower()
    if lowered in SENSITIVE_QUERY_PARAMS:
        return True
    return bool(_SENSITIVE_KEY_TOKEN_RE.search(lowered))


def _sanitize_query_pairs(
    raw_query: str,
    *,
    depth: int = 0,
) -> tuple[str, bool]:
    if not raw_query:
        return "", False

    pairs = parse_qsl(raw_query, keep_blank_values=True)
    sanitized_pairs: list[tuple[str, str]] = []
    was_modified = False

    for key, value in pairs:
        if _is_tracking_param(key):
            was_modified = True
            continue

        if _is_sensitive_param_key(key):
            if value != "":
                sanitized_pairs.append((key, "REDACTED"))
                if value != "REDACTED":
                    was_modified = True
            else:
                sanitized_pairs.append((key, ""))
            continue

        stripped_val = value.strip()
        if _EMAIL_VALUE_RE.match(stripped_val) or _JWT_VALUE_RE.match(stripped_val):
            sanitized_pairs.append((key, "REDACTED"))
            was_modified = True
            continue

        if depth < 2 and re.match(r"^https?://", stripped_val, re.IGNORECASE):
            try:
                nested_sanitized, nested_modified = sanitize_url_for_threat_intel(
                    stripped_val, _depth=depth + 1
                )
                sanitized_pairs.append((key, nested_sanitized))
                if nested_modified or nested_sanitized != value:
                    was_modified = True
                continue
            except UnsafeUrlError:
                sanitized_pairs.append((key, "REDACTED"))
                was_modified = True
                continue

        sanitized_pairs.append((key, value))

    encoded = urlencode(sanitized_pairs, doseq=True)
    return encoded, was_modified


def sanitize_url_for_threat_intel(
    raw_url: str,
    *,
    _depth: int = 0,
) -> tuple[str, bool]:
    """
    Build a privacy-preserving lookup representation for external threat-intel APIs:
    - Strips embedded userinfo credentials (username:password@).
    - Strips URL fragments (#...).
    - Drops tracking parameters (utm_*, fbclid, gclid, etc.).
    - Redacts sensitive query parameters and nested redirect secrets.
    """
    (
        _cleaned,
        parsed,
        scheme,
        ascii_hostname,
        _has_non_ascii,
        port,
        _is_ip,
        _is_private_ip,
        _is_obfuscated_ip,
        _canonical_ip,
        _is_internal_host,
    ) = _parse_and_validate_base(raw_url)

    clean_netloc = _build_clean_netloc(scheme, ascii_hostname, port)
    sanitized_query, query_modified = _sanitize_query_pairs(parsed.query or "", depth=_depth)

    had_userinfo = bool(parsed.username or parsed.password or "@" in parsed.netloc)
    had_fragment = bool(parsed.fragment)
    was_modified = had_userinfo or had_fragment or query_modified

    lookup_url = urlunparse(
        (scheme, clean_netloc, parsed.path or "", parsed.params or "", sanitized_query, "")
    )
    return lookup_url, was_modified


def is_private_or_reserved_url(raw_url: str) -> bool:
    """Fail-closed check returning True if the URL is invalid or targets a private/internal host."""
    try:
        (
            _cleaned,
            _parsed,
            _scheme,
            _ascii_hostname,
            _has_non_ascii,
            _port,
            _is_ip,
            _is_private_ip,
            _is_obfuscated_ip,
            _canonical_ip,
            is_internal_host,
        ) = _parse_and_validate_base(raw_url)
        return is_internal_host
    except UnsafeUrlError:
        return True


def analyze_url_statically(raw_url: str) -> StaticUrlAnalysis:
    (
        cleaned,
        parsed,
        scheme,
        hostname,
        has_non_ascii,
        port,
        is_ip,
        _is_private_ip,
        is_obfuscated_ip,
        canonical_ip,
        is_internal_host,
    ) = _parse_and_validate_base(raw_url)

    clean_netloc = _build_clean_netloc(scheme, hostname, port)
    normalized_url = urlunparse(
        (scheme, clean_netloc, parsed.path or "", parsed.params or "", parsed.query or "", "")
    )
    lookup_url, was_sanitized_for_lookup = sanitize_url_for_threat_intel(cleaned)

    indicators: list[UrlIndicator] = []
    score = 0

    if scheme != "https":
        indicators.append(
            UrlIndicator(
                label="HTTPS Encryption",
                value="Not using HTTPS (unencrypted http:// link)",
            )
        )
        score += 14
    else:
        indicators.append(
            UrlIndicator(
                label="HTTPS Encryption",
                value="Uses HTTPS (does not guarantee the site is legitimate)",
            )
        )

    if is_internal_host:
        host_note = f"{hostname} -> {canonical_ip}" if is_obfuscated_ip and canonical_ip else hostname
        indicators.append(
            UrlIndicator(
                label="Internal / Reserved Host",
                value=f"Points to a local, private, or metadata address ({host_note})",
            )
        )
        score += 35

    if is_obfuscated_ip:
        indicators.append(
            UrlIndicator(
                label="Obfuscated IP Hostname",
                value=f"Disguises IP address '{hostname}' as '{canonical_ip}'",
            )
        )
        score += 40
    elif is_ip:
        indicators.append(
            UrlIndicator(
                label="IP-Address Hostname",
                value=f"Uses raw IP address ({canonical_ip or hostname}) instead of a domain name",
            )
        )
        score += 32

    if "\\" in parsed.netloc or "\\" in cleaned.split("?", 1)[0]:
        indicators.append(
            UrlIndicator(
                label="Backslash Authority Confusion",
                value="Contains '\\' in address path/authority, a known browser spoofing trick",
            )
        )
        score += 35

    if parsed.username or parsed.password or "@" in parsed.netloc:
        indicators.append(
            UrlIndicator(
                label="Embedded '@' / Userinfo Trick",
                value="URL uses '@' notation, often used to disguise the real destination domain",
            )
        )
        score += 38

    if hostname in KNOWN_URL_SHORTENERS or any(hostname.endswith(f".{s}") for s in KNOWN_URL_SHORTENERS):
        indicators.append(
            UrlIndicator(
                label="URL Shortener Detected",
                value=f"Shortened link ({hostname}) hides the final destination website",
            )
        )
        score += 32

    if "xn--" in hostname or has_non_ascii:
        indicators.append(
            UrlIndicator(
                label="Punycode / Internationalized Domain",
                value="Uses xn-- or non-ASCII characters which can disguise lookalike domains",
            )
        )
        score += 24

    labels = [lbl for lbl in hostname.split(".") if lbl]
    effective_labels = labels[1:] if labels and labels[0] == "www" else labels
    two_part_suffix = len(effective_labels) >= 3 and ".".join(effective_labels[-2:]) in {
        "co.in", "gov.in", "org.in", "nic.in", "ac.in", "edu.in", "net.in", "co.uk", "org.uk", "com.au"
    }
    subdomain_depth = len(effective_labels) - (3 if two_part_suffix else 2)
    if not is_ip and not _is_official_domain(hostname) and subdomain_depth >= 2:
        indicators.append(
            UrlIndicator(
                label="Deep Subdomain Structure",
                value=f"Hostname has {len(labels)} dot-separated levels",
            )
        )
        score += 18

    domain_tokens = set(re.findall(r"[a-z0-9]+", hostname))
    path_tokens = set(re.findall(r"[a-z0-9]+", (parsed.path or "").lower()))
    matched_brands = sorted(domain_tokens & TRUSTED_INDIAN_BRAND_TOKENS)
    matched_actions = sorted((domain_tokens | path_tokens) & PHISHING_ACTION_TOKENS)

    if matched_brands and not _is_official_domain(hostname):
        indicators.append(
            UrlIndicator(
                label="Possible Brand Impersonation",
                value=f"Contains '{', '.join(matched_brands)}' outside known official domains",
            )
        )
        score += 36
    elif not is_ip and not _is_official_domain(hostname) and len(matched_actions) >= 2:
        indicators.append(
            UrlIndicator(
                label="Suspicious Verification Keywords",
                value=f"Contains phishing-prone keywords: {', '.join(matched_actions[:4])}",
            )
        )
        score += 22

    if not is_ip and labels and labels[-1] in SUSPICIOUS_TLDS:
        indicators.append(
            UrlIndicator(
                label="High-Abuse Top-Level Domain",
                value=f"Uses '.{labels[-1]}' domain extension frequently seen in throwaway phishing links",
            )
        )
        score += 16

    query_params = parse_qs(parsed.query or "", keep_blank_values=False)
    for param_key, param_values in query_params.items():
        if param_key.lower() in REDIRECT_PARAM_KEYS and any(
            re.search(r"https?://", v, re.IGNORECASE) for v in param_values
        ):
            indicators.append(
                UrlIndicator(
                    label="Nested Redirect Parameter",
                    value=f"Query parameter '{param_key}' embeds an external URL target",
                )
            )
            score += 20
            break

    if port is not None and port not in {80, 443}:
        indicators.append(UrlIndicator(label="Non-Standard Port", value=f"Specifies port :{port}"))
        score += 15

    if len(normalized_url) > 120:
        indicators.append(
            UrlIndicator(label="Unusually Long URL", value=f"Length is {len(normalized_url)} characters")
        )
        score += 10

    warning_signals_present = score >= 18 or (
        scheme != "https" and score >= 14 and len(matched_actions) >= 1
    )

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
        lookup_url=lookup_url,
        was_sanitized_for_lookup=was_sanitized_for_lookup,
    )