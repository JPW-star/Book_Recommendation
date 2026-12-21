"""JWT issuing/rotation and the httpOnly refresh cookie.

The access token travels in JSON bodies only; the refresh token only in the
``refresh_token`` cookie (HttpOnly, SameSite=Lax, Path=/api/v1/auth/, Secure in prod).

Rotation and concurrent refreshes (spec §4.2)
---------------------------------------------
Every refresh blacklists the presented token and mints a new one. Two tabs (or a retry) may
send the same cookie at the same time; exactly one of them wins the rotation, because the
rotation is claimed by inserting the token's unique ``BlacklistedToken`` row. The new pair is
remembered in the Django cache for ``REFRESH_GRACE_SECONDS`` under the old token's ``jti``, so
a duplicate request with the old token inside that window gets the **same** new pair instead
of a 401 (which would also have deleted the winner's fresh cookie). The cached pair is handed
out only while its refresh token is still valid (not revoked by logout / password change).
The grace window needs a cache shared by every worker process in production (Redis, Memcached);
with the default per-process LocMemCache a duplicate that lands on another worker just gets a
401 that leaves the cookie alone.
"""

import contextlib
from dataclasses import dataclass

from django.conf import settings
from django.core.cache import cache
from django.db import IntegrityError, transaction
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings as jwt_settings
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.utils import datetime_from_epoch

from .models import User

#: how long a rotated refresh token keeps answering with the pair it was rotated into
REFRESH_GRACE_SECONDS = 30
_GRACE_KEY = "auth:refresh-grace:{jti}"
_GRACE_MAX_HOPS = 3  # old -> new -> newer ... (the winner tab may refresh again meanwhile)


@dataclass(frozen=True)
class TokenPair:
    access: str
    refresh: str


class RefreshFailed(Exception):
    """The refresh token is missing, invalid, expired, blacklisted, or its user is gone.

    ``clear_cookie`` is False when the token itself was genuine but already rotated or revoked:
    the browser may already hold a newer cookie (set by a concurrent refresh), so the 401 must
    not delete it.
    """

    def __init__(self, reason: str, *, clear_cookie: bool = True):
        super().__init__(reason)
        self.reason = reason
        self.clear_cookie = clear_cookie


class _RefreshTokenNoBlacklistCheck(RefreshToken):
    """Verifies signature, expiry and token type; the blacklist is checked by the caller."""

    def check_blacklist(self) -> None:
        return None


def issue_tokens(user: User) -> TokenPair:
    refresh = RefreshToken.for_user(user)
    return TokenPair(access=str(refresh.access_token), refresh=str(refresh))


def _grace_key(jti: str) -> str:
    return _GRACE_KEY.format(jti=jti)


def _is_blacklisted(jti: str) -> bool:
    return BlacklistedToken.objects.filter(token__jti=jti).exists()


def _grace_pair(jti: str, user: User) -> TokenPair | None:
    """The still-valid pair ``jti`` was rotated into within the grace window, if any."""
    for _ in range(_GRACE_MAX_HOPS):
        entry = cache.get(_grace_key(jti))
        if not entry or entry.get("user_id") != user.pk:
            return None
        if not _is_blacklisted(entry["jti"]):
            return TokenPair(access=entry["access"], refresh=entry["refresh"])
        jti = entry["jti"]  # rotated again meanwhile (or revoked: then there is no entry)
    return None


def _active_user(user_id) -> User | None:
    if not user_id:
        return None
    return User.objects.filter(pk=user_id, is_active=True).first()


def rotate_refresh(raw_refresh: str | None) -> tuple[User, TokenPair]:
    """Validate ``raw_refresh``, blacklist it and return a fresh pair (rotation).

    A token that was rotated less than ``REFRESH_GRACE_SECONDS`` ago returns the pair it was
    rotated into (concurrent refresh). Raises :class:`RefreshFailed` otherwise.
    """
    if not raw_refresh:
        raise RefreshFailed("missing")
    try:
        refresh = _RefreshTokenNoBlacklistCheck(raw_refresh)  # signature, expiry, type
    except TokenError as exc:
        raise RefreshFailed("invalid") from exc

    user = _active_user(refresh.payload.get(jwt_settings.USER_ID_CLAIM))
    if user is None:
        raise RefreshFailed("no_active_user")

    old_jti = refresh[jwt_settings.JTI_CLAIM]
    replay = _grace_pair(old_jti, user)
    if replay is not None:
        return user, replay
    if _is_blacklisted(old_jti):
        raise RefreshFailed("blacklisted", clear_cookie=False)

    outstanding, _ = OutstandingToken.objects.get_or_create(
        jti=old_jti,
        defaults={
            "user": user,
            "created_at": refresh.current_time,
            "token": raw_refresh,
            "expires_at": datetime_from_epoch(refresh["exp"]),
        },
    )
    grace_key = _grace_key(old_jti)
    try:
        with transaction.atomic():
            # The unique BlacklistedToken row is the rotation claim: of two concurrent requests
            # with the same token only one gets past this insert (first statement = write lock).
            BlacklistedToken.objects.create(token=outstanding)
            access = str(refresh.access_token)
            refresh.set_jti()
            refresh.set_exp()
            refresh.set_iat()
            refresh.outstand()
            pair = TokenPair(access=access, refresh=str(refresh))
            # written before commit, so a loser that sees our row also sees the entry
            cache.set(
                grace_key,
                {
                    "user_id": user.pk,
                    "jti": refresh[jwt_settings.JTI_CLAIM],
                    "access": pair.access,
                    "refresh": pair.refresh,
                },
                REFRESH_GRACE_SECONDS,
            )
    except IntegrityError:
        # lost the race: hand out the winner's pair
        replay = _grace_pair(old_jti, user)
        if replay is not None:
            return user, replay
        raise RefreshFailed("blacklisted", clear_cookie=False) from None
    except BaseException:
        cache.delete(grace_key)
        raise
    return user, pair


def blacklist_refresh(raw_refresh: str | None) -> None:
    """Blacklist a refresh token if it is still valid; silently ignore garbage.

    Also revokes what the token was rotated into during the grace window, so logging out with
    a cookie that a concurrent refresh had just replaced leaves no live descendant behind.
    """
    if not raw_refresh:
        return
    try:
        token = _RefreshTokenNoBlacklistCheck(raw_refresh)
    except TokenError:
        return
    jti = token[jwt_settings.JTI_CLAIM]
    with contextlib.suppress(TokenError):
        token.blacklist()
    for _ in range(_GRACE_MAX_HOPS):
        entry = cache.get(_grace_key(jti))
        if not entry:
            break
        cache.delete(_grace_key(jti))
        jti = entry["jti"]
        with contextlib.suppress(TokenError):
            RefreshToken(entry["refresh"]).blacklist()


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
