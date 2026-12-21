"""Notification service (spec §3). Other apps create notifications only through ``notify``."""

import logging

from django.http import Http404

from .models import Notification

logger = logging.getLogger(__name__)

# for these types an identical *unread* notification is reused instead of stacking duplicates
# (e.g. like -> unlike -> like spam)
_DEDUPE_TYPES = {Notification.Type.FOLLOW, Notification.Type.THREAD_LIKE}


def notify(
    recipient,
    type: str,
    *,
    actor=None,
    thread=None,
    comment=None,
    payload: dict | None = None,
) -> Notification | None:
    """Create a notification for ``recipient``.

    Returns ``None`` when ``recipient`` is the ``actor`` (no self-notifications).
    For FOLLOW / THREAD_LIKE an existing identical unread notification is returned instead of
    creating a duplicate.
    """
    if recipient is None:
        return None
    if actor is not None and actor.pk == recipient.pk:
        return None
    if type not in Notification.Type.values:
        raise ValueError(f"Unknown notification type: {type}")

    if type in _DEDUPE_TYPES:
        existing = (
            Notification.objects.filter(
                recipient=recipient,
                actor=actor,
                type=type,
                thread=thread,
                is_read=False,
            )
            .order_by("-created_at")
            .first()
        )
        if existing is not None:
            return existing

    return Notification.objects.create(
        recipient=recipient,
        actor=actor,
        type=type,
        thread=thread,
        comment=comment,
        payload=payload or {},
    )


def mark_read(user, notification_id: int) -> None:
    """Mark one of ``user``'s notifications read. Raises ``Http404`` for anyone else's id."""
    matched = Notification.objects.filter(pk=notification_id, recipient=user).update(is_read=True)
    if not matched:
        raise Http404("No such notification for this user.")


def mark_all_read(user) -> int:
    """Mark every unread notification of ``user`` read. Returns how many changed."""
    return Notification.objects.filter(recipient=user, is_read=False).update(is_read=True)
