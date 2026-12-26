"""Bearer-token auth and a small in-memory rate limiter for HTTP mode."""
from __future__ import annotations

import hashlib
import hmac
import os
import threading
import time
from collections import deque

from assignment import RATE_LIMIT_PER_MIN


def parse_notice_tokens(raw: str | None = None) -> dict[str, str]:
    """Parse NOTICE_TOKENS formatted as token:role pairs."""
    raw = os.environ.get("NOTICE_TOKENS", "") if raw is None else raw
    tokens: dict[str, str] = {}
    for entry in raw.split(","):
        if ":" not in entry:
            continue
        token, role = entry.rsplit(":", 1)
        token = token.strip()
        role = role.strip().lower()
        if token and role in {"student", "faculty"}:
            tokens[token] = role
    return tokens


def validate_bearer_token(header: str | None, tokens: dict[str, str] | None = None) -> tuple[str, str]:
    """Validate an Authorization header and return (role, principal_id).

    The principal ID is a short hash of the token so logs/rate-limit keys do not
    need to store the raw secret.
    """
    if not header:
        raise PermissionError("HTTP requests require Authorization: Bearer <token>")

    scheme, separator, credentials = header.strip().partition(" ")
    if not separator or scheme.lower() != "bearer":
        raise PermissionError("HTTP requests require Authorization: Bearer <token>")

    presented = credentials.strip()
    if not presented:
        raise PermissionError("bearer token is empty")

    allowed = parse_notice_tokens() if tokens is None else tokens
    matched_role = None
    for token, role in allowed.items():
        if role in {"student", "faculty"} and hmac.compare_digest(presented, token):
            matched_role = role
    if matched_role is None:
        raise PermissionError("invalid bearer token")

    principal_id = hashlib.sha256(presented.encode("utf-8")).hexdigest()[:16]
    return matched_role, principal_id


class SlidingWindowRateLimiter:
    """Simple per-principal sliding-window limiter."""

    def __init__(self, limit: int = RATE_LIMIT_PER_MIN, window_seconds: float = 60.0):
        self.limit = limit
        self.window_seconds = window_seconds
        self._calls: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, principal: str, now: float | None = None) -> None:
        now = time.monotonic() if now is None else now
        with self._lock:
            history = self._calls.setdefault(principal, deque())
            cutoff = now - self.window_seconds
            while history and history[0] <= cutoff:
                history.popleft()
            if len(history) >= self.limit:
                raise PermissionError(f"rate limit exceeded: maximum {self.limit} calls per minute")
            history.append(now)
