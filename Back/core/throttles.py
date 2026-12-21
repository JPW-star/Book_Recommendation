"""Scoped throttles. Rates live in ``REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]``."""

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
