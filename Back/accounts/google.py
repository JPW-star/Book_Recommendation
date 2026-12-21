"""Google Identity Services ID-token verification (no client secret involved)."""

import logging
from dataclasses import dataclass

from django.conf import settings
from google.auth import exceptions as google_exceptions
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

logger = logging.getLogger(__name__)

_CLOCK_SKEW_SECONDS = 10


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


def verify_credential(credential: str) -> GoogleIdentity:
    """Verify a GIS ``credential`` (ID token) against ``settings.GOOGLE_CLIENT_ID``.

    Requires ``email_verified``. Raises InvalidGoogleToken / GoogleNotConfigured /
    GoogleUnavailable.
    """
    client_id = settings.GOOGLE_CLIENT_ID
    if not client_id:
        raise GoogleNotConfigured
    try:
        info = id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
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
