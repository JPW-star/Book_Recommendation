"""JWT issuing/rotation and the httpOnly refresh cookie.

The access token travels in JSON bodies only; the refresh token only in the
``refresh_token`` cookie (HttpOnly, SameSite=Lax, Path=/api/v1/auth/, Secure in prod).
"""

import contextlib
from dataclasses import dataclass

from django.conf import settings
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


@dataclass(frozen=True)
class TokenPair:
    access: str
    refresh: str


class RefreshFailed(Exception):
    """The refresh token is missing, invalid, expired, blacklisted, or its user is gone."""


def issue_tokens(user: User) -> TokenPair:
    refresh = RefreshToken.for_user(user)
    return TokenPair(access=str(refresh.access_token), refresh=str(refresh))


def rotate_refresh(raw_refresh: str | None) -> tuple[User, TokenPair]:
    """Validate ``raw_refresh``, blacklist it and return a fresh pair (rotation)."""
    if not raw_refresh:
        raise RefreshFailed("missing")
    try:
        refresh = RefreshToken(raw_refresh)  # verifies signature, expiry and blacklist
    except TokenError as exc:
        raise RefreshFailed("invalid") from exc

    user_id = refresh.payload.get(jwt_settings.USER_ID_CLAIM)
    user = User.objects.filter(pk=user_id, is_active=True).first() if user_id else None
    if user is None:
        raise RefreshFailed("no_active_user")

    access = str(refresh.access_token)
    refresh.blacklist()
    refresh.set_jti()
    refresh.set_exp()
    refresh.set_iat()
    refresh.outstand()
    return user, TokenPair(access=access, refresh=str(refresh))


def blacklist_refresh(raw_refresh: str | None) -> None:
    """Blacklist a refresh token if it is still valid; silently ignore garbage."""
    if not raw_refresh:
        return
    with contextlib.suppress(TokenError):
        RefreshToken(raw_refresh).blacklist()


def blacklist_all_for_user(user: User) -> int:
    """Blacklist every outstanding refresh token of ``user`` (logout everywhere)."""
    pending = OutstandingToken.objects.filter(user_id=user.pk, blacklistedtoken__isnull=True)
    rows = [BlacklistedToken(token=token) for token in pending]
    BlacklistedToken.objects.bulk_create(rows, ignore_conflicts=True)
    return len(rows)


def set_refresh_cookie(response, refresh: str) -> None:
    response.set_cookie(
        settings.AUTH_REFRESH_COOKIE_NAME,
        refresh,
        max_age=int(jwt_settings.REFRESH_TOKEN_LIFETIME.total_seconds()),
        path=settings.AUTH_REFRESH_COOKIE_PATH,
        secure=settings.AUTH_REFRESH_COOKIE_SECURE,
        httponly=True,
        samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
    )


def clear_refresh_cookie(response) -> None:
    response.delete_cookie(
        settings.AUTH_REFRESH_COOKIE_NAME,
        path=settings.AUTH_REFRESH_COOKIE_PATH,
        samesite=settings.AUTH_REFRESH_COOKIE_SAMESITE,
    )


def get_refresh_cookie(request) -> str | None:
    return request.COOKIES.get(settings.AUTH_REFRESH_COOKIE_NAME)
