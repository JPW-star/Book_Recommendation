"""Google Identity Services ID-token verification (no client secret involved).

Google's signing certificates are fetched through one module-level transport (a shared
``requests.Session`` with a short timeout) and kept in memory for as long as Google's
``Cache-Control: max-age`` allows (capped), so a normal sign-in does not hit Google at all and
an outage turns into a quick 503 instead of a hung request. A credential that is not even
shaped like a signed JWT is rejected before any network access; a well-formed token whose key
id is unknown triggers at most one refetch per ``_KID_REFETCH_SECONDS`` (Google publishes new
keys before using them, so this only matters right after a rotation).
"""

import base64
import json
import logging
import re
import threading
import time
from dataclasses import dataclass

import requests
from django.conf import settings
from google.auth import exceptions as google_exceptions
from google.auth import transport
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

logger = logging.getLogger(__name__)

_CLOCK_SKEW_SECONDS = 10
CERTS_URL = "https://www.googleapis.com/oauth2/v1/certs"  # what verify_oauth2_token fetches
_FETCH_TIMEOUT_SECONDS = 5
_DEFAULT_TTL_SECONDS = 3600
_MAX_TTL_SECONDS = 6 * 3600
_KID_REFETCH_SECONDS = 60
_MAX_AGE_RE = re.compile(r"max-age=(\d+)")
_MAX_CREDENTIAL_LENGTH = 4096


class GoogleNotConfigured(Exception):
    pass


class InvalidGoogleToken(Exception):
    pass


class GoogleUnavailable(Exception):
    pass


@dataclass(frozen=True)
class GoogleIdentity:
    sub: str
    email: str
    name: str


class _CachedResponse(transport.Response):
    def __init__(self, status: int, headers, data: bytes):
        self._status, self._headers, self._data = status, dict(headers), data

    @property
    def status(self):
        return self._status

    @property
    def headers(self):
        return self._headers

    @property
    def data(self):
        return self._data


class CachingCertsRequest(transport.Request):
    """google-auth transport: GETs of ``CERTS_URL`` are served from memory while fresh.

    Every network call goes through one shared ``requests.Session`` (connection reuse) with
    ``_FETCH_TIMEOUT_SECONDS``. Thread-safe; a failed refetch is not cached.
    """

    def __init__(self, inner=None):
        self._inner = inner or google_requests.Request(session=requests.Session())
        self._lock = threading.Lock()
        self._response: _CachedResponse | None = None
        self._expires_at = 0.0
        self._fetched_at = float("-inf")

    @staticmethod
    def _now() -> float:
        return time.monotonic()

    def clear(self) -> None:
        with self._lock:
            self._response, self._expires_at, self._fetched_at = None, 0.0, float("-inf")

    def _ttl(self, headers) -> float:
        match = _MAX_AGE_RE.search(str(headers.get("cache-control", "") or ""))
        ttl = int(match.group(1)) if match else _DEFAULT_TTL_SECONDS
        return float(min(max(ttl, 0), _MAX_TTL_SECONDS))

    def _fetch(self) -> _CachedResponse:
        response = self._inner(CERTS_URL, method="GET", timeout=_FETCH_TIMEOUT_SECONDS)
        cached = _CachedResponse(response.status, response.headers, response.data)
        if cached.status == 200:
            now = self._now()
            self._response = cached
            self._fetched_at = now
            self._expires_at = now + self._ttl(cached.headers)
        return cached

    def ensure_key(self, kid: str) -> None:
        """Refetch early if ``kid`` is unknown (rate-limited), e.g. right after a key rotation."""
        with self._lock:
            known = self._known_kids()
            if self._response is None or kid in known:
                return
            if self._now() - self._fetched_at < _KID_REFETCH_SECONDS:
                return
            self._fetch()

    def _known_kids(self) -> set[str]:
        if self._response is None:
            return set()
        try:
            return set(json.loads(self._response.data.decode("utf-8")))
        except (ValueError, TypeError):
            return set()

    def __call__(self, url, method="GET", body=None, headers=None, timeout=None, **kwargs):
        if url != CERTS_URL or method != "GET":
            return self._inner(
                url,
                method=method,
                body=body,
                headers=headers,
                timeout=timeout or _FETCH_TIMEOUT_SECONDS,
                **kwargs,
            )
        with self._lock:
            if self._response is not None and self._now() < self._expires_at:
                return self._response
            return self._fetch()


_transport = CachingCertsRequest()


def _unverified_kid(credential: str) -> str:
    """The ``kid`` of a compact RS256 JWT, or InvalidGoogleToken (no network involved)."""
    if not credential or len(credential) > _MAX_CREDENTIAL_LENGTH:
        raise InvalidGoogleToken
    parts = credential.split(".")
    if len(parts) != 3 or not all(parts):
        raise InvalidGoogleToken
    try:
        segment = parts[0]
        header = json.loads(base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4)))
    except (ValueError, TypeError) as exc:
        raise InvalidGoogleToken from exc
    if not isinstance(header, dict) or header.get("alg") != "RS256":
        raise InvalidGoogleToken
    kid = header.get("kid")
    if not isinstance(kid, str) or not kid:
        raise InvalidGoogleToken
    return kid


def verify_credential(credential: str) -> GoogleIdentity:
    """Verify a GIS ``credential`` (ID token) against ``settings.GOOGLE_CLIENT_ID``.

    Requires ``email_verified``. Raises InvalidGoogleToken / GoogleNotConfigured /
    GoogleUnavailable.
    """
    client_id = settings.GOOGLE_CLIENT_ID
    if not client_id:
        raise GoogleNotConfigured
    kid = _unverified_kid(credential)
    try:
        _transport.ensure_key(kid)
        info = id_token.verify_oauth2_token(
            credential,
            _transport,
            audience=client_id,
            clock_skew_in_seconds=_CLOCK_SKEW_SECONDS,
        )
    except google_exceptions.TransportError as exc:
        logger.warning("Google certificate fetch failed: %s", type(exc).__name__)
        raise GoogleUnavailable from exc
    except (ValueError, google_exceptions.GoogleAuthError) as exc:
        raise InvalidGoogleToken from exc

    sub = str(info.get("sub") or "")
    email = str(info.get("email") or "").strip()
    if not sub or not email:
        raise InvalidGoogleToken
    if info.get("email_verified") not in (True, "true", "True"):
        raise InvalidGoogleToken
    return GoogleIdentity(sub=sub, email=email, name=str(info.get("name") or ""))
