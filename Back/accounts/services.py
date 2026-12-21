"""Account use-cases: registration, Google sign-in, password change, deletion, follow."""

import logging
import re
import secrets

from django.db import IntegrityError, transaction

from core.exceptions import ApiError
from gamification.services import on_account_deleted, on_follow
from notifications.models import Notification
from notifications.services import delete_for_account, notify

from .google import GoogleIdentity
from .models import Follow, User
from .tokens import blacklist_all_for_user

logger = logging.getLogger(__name__)

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
USERNAME_MIN, USERNAME_MAX = 3, 20
# would collide with /api/v1/users/<fixed path>/ routes or impersonate staff
RESERVED_USERNAMES = frozenset(
    {"me", "ranking", "admin", "administrator", "root", "staff", "system", "moderator", "support"}
)


def email_taken(email: str, *, exclude_pk: int | None = None) -> bool:
    qs = User.objects.filter(email__iexact=email.strip())
    if exclude_pk is not None:
        qs = qs.exclude(pk=exclude_pk)
    return qs.exists()


def username_taken(username: str) -> bool:
    if username.lower() in RESERVED_USERNAMES:
        return True
    return User.objects.filter(username__iexact=username).exists()


def normalize_username_base(raw: str) -> str:
    """Turn an email local part into a valid username base (``[a-z0-9_]``, 3..16 chars)."""
    base = re.sub(r"[^a-z0-9_]+", "_", raw.lower())
    base = re.sub(r"_+", "_", base).strip("_")
    base = base[:16].rstrip("_")
    if len(base) < USERNAME_MIN:
        base = (base + "_user").strip("_")[:16] if base else "user"
    return base


def generate_unique_username(raw: str) -> str:
    base = normalize_username_base(raw)
    if not username_taken(base):
        return base
    for n in range(1, 1000):
        suffix = str(n)
        candidate = f"{base[: USERNAME_MAX - len(suffix)]}{suffix}"
        if not username_taken(candidate):
            return candidate
    return f"{base[:11]}_{secrets.token_hex(4)}"


def register_user(*, username: str, email: str, password: str) -> User:
    """Create a local account. Input is assumed validated by RegisterSerializer."""
    return User.objects.create_user(username=username, email=email.strip(), password=password)


def google_sign_in(identity: GoogleIdentity) -> tuple[User, bool]:
    """Log in (or sign up) by Google ``sub``. Returns ``(user, created)``.

    * a user already linked to ``sub`` -> that user
    * an existing account with the same email but not linked -> 409 ``email_conflict``
      (never auto-link: prevents pre-account hijacking)
    * otherwise -> new user with a unique username and an unusable password
    """
    user = User.objects.filter(google_sub=identity.sub).first()
    if user is not None:
        _ensure_active(user)
        return user, False

    if email_taken(identity.email):
        raise ApiError(
            "email_conflict",
            "이미 같은 이메일로 가입된 계정이 있습니다. 기존 계정으로 로그인해 주세요.",
            status_code=409,
        )

    try:
        with transaction.atomic():
            user = User(
                username=generate_unique_username(identity.email.split("@", 1)[0]),
                email=identity.email,
                google_sub=identity.sub,
            )
            user.set_unusable_password()
            user.save()
    except IntegrityError:
        # concurrent first sign-in with the same sub (or a username race): reuse the winner
        user = User.objects.filter(google_sub=identity.sub).first()
        if user is None:
            raise
        _ensure_active(user)
        return user, False
    logger.info("created user %s via Google sign-in", user.pk)
    return user, True


def _ensure_active(user: User) -> None:
    if not user.is_active:
        raise ApiError("account_inactive", "비활성화된 계정입니다.", status_code=403)


def change_password(user: User, new_password: str) -> None:
    """Set a new password and log out every other session (blacklist refresh tokens)."""
    with transaction.atomic():
        user.set_password(new_password)
        user.save(update_fields=["password"])
        blacklist_all_for_user(user)


def delete_account(user: User) -> None:
    """Delete ``user`` and everything that cascades with it.

    First takes back the points other users earned through the account's content and likes
    (``gamification.services.on_account_deleted``: commenters on its threads, authors it liked)
    and the like/comment notifications its content caused, then revokes every refresh token.
    All in one transaction.
    """
    with transaction.atomic():
        on_account_deleted(user)
        delete_for_account(user)
        blacklist_all_for_user(user)
        user.delete()


# ---------------------------------------------------------------------------
# follow
# ---------------------------------------------------------------------------
def _ensure_not_self(follower: User, target: User) -> None:
    if follower.pk == target.pk:
        raise ApiError("cannot_follow_self", "자기 자신은 팔로우할 수 없습니다.")


def follow_user(follower: User, target: User) -> bool:
    """``follower`` follows ``target``. Idempotent; returns True only when newly created.

    A new follow sends a FOLLOW notification (deduped while unread) and evaluates the
    target's follower badges. Concurrent double clicks are safe: ``get_or_create`` catches
    the unique-constraint race and returns the winner's row.
    """
    _ensure_not_self(follower, target)
    with transaction.atomic():
        _, created = Follow.objects.get_or_create(follower=follower, following=target)
        if created:
            notify(target, Notification.Type.FOLLOW, actor=follower)
            on_follow(follower, target)
    if created:
        logger.info("user %s followed user %s", follower.pk, target.pk)
    return created


def unfollow_user(follower: User, target: User) -> bool:
    """Remove the follow if present (no notification). Returns True if a row was deleted."""
    _ensure_not_self(follower, target)
    deleted, _ = Follow.objects.filter(follower=follower, following=target).delete()
    return bool(deleted)
