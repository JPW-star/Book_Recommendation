"""Scoped throttles. Rates live in ``REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]``.

Client IPs come from DRF's ``get_ident``, which trusts ``X-Forwarded-For`` only as far as
``REST_FRAMEWORK["NUM_PROXIES"]`` allows (env ``DJANGO_NUM_PROXIES``, default 0 = REMOTE_ADDR).
"""

import contextlib
import hashlib

from rest_framework.throttling import SimpleRateThrottle, UserRateThrottle


class _IPRateThrottle(SimpleRateThrottle):
    """Throttle by client IP regardless of authentication (for anonymous auth endpoints)."""

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class LoginRateThrottle(_IPRateThrottle):
    scope = "login"


class RegisterRateThrottle(_IPRateThrottle):
    scope = "register"


class AIRateThrottle(UserRateThrottle):
    """Per-user (falls back to IP when anonymous)."""

    scope = "ai"


class LoginFailureThrottle(SimpleRateThrottle):
    """Per-username budget of *failed* logins (spec §4.2), on top of the per-IP ``login`` rate.

    Stops password guessing against one account from many IPs. Not a ``throttle_classes``
    entry: the login view builds it with the submitted username after validation, calls
    :meth:`allow_request` (which reserves one attempt atomically, so parallel guesses cannot
    overrun the budget) and :meth:`release` after a successful sign-in, so only failures count.

    Fixed window: the budget resets ``duration`` after the first counted failure. Keyed by the
    trimmed, lower-cased username (logins are case-insensitive), hashed into a safe cache key.
    """

    scope = "login_failure"

    def __init__(self, username: str):
        super().__init__()
        self.username = username
        self.key: str | None = None
        self._reserved = False

    def get_cache_key(self, request, view):
        normalized = (self.username or "").strip().lower()
        if not normalized:
            return None
        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:40]
        return self.cache_format % {"scope": self.scope, "ident": digest}

    def allow_request(self, request, view) -> bool:
        if self.rate is None:
            return True
        self.key = self.get_cache_key(request, view)
        if self.key is None:
            return True
        self.now = self.timer()
        self.cache.add(f"{self.key}:start", self.now, self.duration)
        self.cache.add(self.key, 0, self.duration)
        try:
            count = self.cache.incr(self.key)
        except ValueError:  # the window expired between add() and incr()
            self.cache.set(f"{self.key}:start", self.now, self.duration)
            self.cache.set(self.key, 1, self.duration)
            count = 1
        if count > self.num_requests:
            return False
        self._reserved = True
        return True

    def release(self) -> None:
        """Give the reserved attempt back (the sign-in succeeded)."""
        if not self._reserved or self.key is None:
            return
        self._reserved = False
        with contextlib.suppress(ValueError):  # window already expired
            self.cache.decr(self.key)

    def wait(self) -> float | None:
        if self.key is None:
            return None
        start = self.cache.get(f"{self.key}:start")
        if start is None:
            return None
        return max(self.duration - (self.now - start), 0)
