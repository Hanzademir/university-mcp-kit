"""Universal HTTPS domain-lock, polite rate limiter, and hard-coded Read-Only SIS Security Firewall."""

from __future__ import annotations

import os
import re
import threading
import time
from typing import Any
from urllib.parse import urlsplit


class SecurityError(ValueError):
    """Raised when a URL violates the university HTTPS domain-lock policy."""


class SisFirewallError(SecurityError):
    """Raised when an operation attempts a forbidden/destructive SIS action."""


_DESTRUCTIVE_KEYWORDS_RE = re.compile(
    r"(?:cancel|delete|remove|drop|withdraw|freeze|suspend|terminate|expel|"
    r"kayit_sil|kayit_dondur|dondur|iptal|cekil|çekil|registration_cancel|"
    r"leave_of_absence|submit_petition|update_personal|change_advisor)",
    re.IGNORECASE,
)


def validate_university_url(url: str, *, allowed_domain: str) -> str:
    """Ensure a URL uses HTTPS and belongs strictly to `allowed_domain` or its subdomains."""
    domain = allowed_domain.strip().lower().lstrip(".")
    if not domain or "." not in domain:
        raise SecurityError(f"Invalid allowed_domain: {allowed_domain!r}")

    parsed = urlsplit(url.strip())
    if parsed.scheme != "https":
        raise SecurityError(f"Only HTTPS URLs are allowed (got {parsed.scheme!r}).")
    host = (parsed.hostname or "").lower()
    if not host or (host != domain and not host.endswith(f".{domain}")):
        raise SecurityError(
            f"Domain lock refused request to {host!r} (only *.{domain} is permitted)."
        )
    return url.strip()


def enforce_sis_firewall(
    url: str,
    *,
    allowed_domain: str,
    allowed_paths: frozenset[str] | None = None,
    payload: dict[str, Any] | None = None,
) -> str:
    """Enforce a strict read-only Student Information System (SIS) firewall before any network call.

    Permanently blocks registration cancellation, registration freeze / leave of absence,
    course drop / withdraw, petition submissions, and personal data modifications.
    """
    try:
        validated = validate_university_url(url, allowed_domain=allowed_domain)
    except SecurityError as exc:
        raise SisFirewallError(f"SIS Security Firewall blocked request: {exc}") from exc

    parsed = urlsplit(validated)
    path = parsed.path or "/"
    if _DESTRUCTIVE_KEYWORDS_RE.search(f"{path}?{parsed.query}"):
        raise SisFirewallError(
            f"SIS Security Firewall blocked '{path}': critical registration/mutation actions "
            "(freeze, cancel, drop, withdraw, delete) are permanently disabled in code."
        )

    if allowed_paths is not None and path not in allowed_paths:
        raise SisFirewallError(
            f"SIS Security Firewall blocked '{path}': not in the read-only allowlist."
        )

    if payload:
        for k, v in payload.items():
            if _DESTRUCTIVE_KEYWORDS_RE.search(str(k)) or _DESTRUCTIVE_KEYWORDS_RE.search(str(v)):
                raise SisFirewallError(
                    f"SIS Security Firewall blocked parameter '{k}': destructive action keyword detected."
                )

    return validated


class RateLimiter:
    """Thread-safe minimum-interval rate limiter to respect university servers."""

    def __init__(self, requests_per_second: float | None = None) -> None:
        if requests_per_second is None:
            raw = os.environ.get("UNI_MCP_RATE_LIMIT", "4.0").strip()
            try:
                rps = float(raw)
            except ValueError:
                rps = 4.0
        else:
            rps = float(requests_per_second)
        self._min_interval = (1.0 / rps) if rps > 0 else 0.0
        self._lock = threading.Lock()
        self._last_ts = 0.0

    def wait(self) -> None:
        if self._min_interval <= 0:
            return
        with self._lock:
            now = time.monotonic()
            remaining = self._min_interval - (now - self._last_ts)
            if remaining > 0:
                time.sleep(remaining)
            self._last_ts = time.monotonic()
