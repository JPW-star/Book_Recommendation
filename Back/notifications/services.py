"""Notification service (spec §3). Other apps create notifications only through ``notify``."""

import logging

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
