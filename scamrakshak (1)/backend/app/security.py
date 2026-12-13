"""
Security utilities for ScamRakshak backend:
1. Single-process, bounded in-memory sliding-window rate limiter for scan endpoints
   (not shared across multiple workers or distributed instances).
2. Trusted-proxy-aware client IP extraction that never blindly trusts X-Forwarded-For.
3. Privacy-safe structured logging (never logs message text, OCR text, URLs, or secrets).
"""

from collections import defaultdict, deque
import ipaddress
import logging
from threading import Lock
import time
from typing import Iterable

from fastapi import Request

logger = logging.getLogger("scamrakshak")


def configure_privacy_safe_logging(level_name: str = "INFO") -> None:
    """Configure application logger with a clean, non-verbose format."""
    level = getattr(logging, level_name.upper(), logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = True


def log_scan_event(
    *,
    scan_type: str,
    outcome: str,
    language: str | None = None,
    status_code: int = 200,
) -> None:
    """
    Emit a privacy-preserving scan audit event.
    Intentionally excludes raw user messages, OCR text, filenames, URLs, and client IPs.
    """
    logger.info(
        "scan_event type=%s outcome=%s lang=%s status=%s",
        scan_type,
        outcome,
        language or "auto",
        status_code,
    )


def parse_trusted_proxy_networks(
    entries: Iterable[str],
) -> tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...]:
    networks: list[ipaddress.IPv4Network | ipaddress.IPv6Network] = []
    for entry in entries:
        cleaned = (entry or "").strip()
        if not cleaned:
            continue
        try:
            networks.append(ipaddress.ip_network(cleaned, strict=False))
        except ValueError:
            continue
    return tuple(networks)


def _is_in_trusted_proxies(
    ip_str: str,
    trusted_networks: tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...],
) -> bool:
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    return any(ip_obj in net for net in trusted_networks)


def extract_client_ip(
    request: Request,
    *,
    trust_proxy_headers: bool = False,
    trusted_networks: tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...] = (),
) -> str:
    """
    Extract client identifier for rate limiting without storing or logging it.

    Only evaluates X-Forwarded-For when `trust_proxy_headers` is enabled AND the
    direct socket peer belongs to `trusted_networks`. Walks hops right-to-left
    and returns the rightmost untrusted valid IP so client-injected leftmost
    headers cannot spoof the rate-limit key.
    """
    direct_host = request.client.host if request.client and request.client.host else ""

    if not trust_proxy_headers or not direct_host or not trusted_networks:
        return direct_host or "unknown"

    if not _is_in_trusted_proxies(direct_host, trusted_networks):
        return direct_host

    forwarded = request.headers.get("x-forwarded-for", "")
    if not forwarded:
        return direct_host

    hops = [part.strip() for part in forwarded.split(",") if part.strip()]
    for hop in reversed(hops):
        try:
            ip_obj = ipaddress.ip_address(hop)
        except ValueError:
            # Stop on malformed hop to avoid trusting spoofed upstream tokens
            break
        if not any(ip_obj in net for net in trusted_networks):
            return str(ip_obj)

    return direct_host


class InMemoryRateLimiter:
    """
    Thread-safe, memory-bounded, single-process sliding-window rate limiter.
    Note: State is local to a single Python process and is not distributed
    across multiple workers or replicas.
    """

    def __init__(
        self, max_requests: int = 60, window_seconds: int = 60, max_keys: int = 2048
    ) -> None:
        self.max_requests = max(1, max_requests)
        self.window_seconds = max(1, window_seconds)
        self.max_keys = max(100, max_keys)
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, client_key: str) -> tuple[bool, int]:
        """
        Check and record a hit for `client_key`.
        Returns `(allowed, retry_after_seconds)`.
        """
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            if len(self._hits) >= self.max_keys and client_key not in self._hits:
                self._evict_stale_keys(cutoff)

            timestamps = self._hits[client_key]
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= self.max_requests:
                oldest = timestamps[0]
                retry_after = max(1, int(self.window_seconds - (now - oldest)) + 1)
                return False, retry_after

            timestamps.append(now)
            return True, 0

    def _evict_stale_keys(self, cutoff: float) -> None:
        stale = [k for k, q in self._hits.items() if not q or q[-1] <= cutoff]
        for k in stale:
            del self._hits[k]
        if len(self._hits) >= self.max_keys:
            oldest_key = next(iter(self._hits), None)
            if oldest_key is not None:
                del self._hits[oldest_key]

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()