"""Notification service (spec §3). Other apps create notifications only through ``notify``."""

import logging

from django.db.models import Q
from django.http import Http404

from threads.models import Comment, Thread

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


# notifications that are about a thread's likes/comments (deleted together with that content);
# FOLLOW, LEVEL_UP, BADGE_ACQUIRED and CONTENT_HIDDEN are never removed this way
_CONTENT_TYPES = (Notification.Type.THREAD_LIKE, Notification.Type.THREAD_COMMENT)


def delete_for_threads(thread_ids) -> int:
    """Delete THREAD_LIKE / THREAD_COMMENT notifications about these threads.

    ``thread_ids``: ids or a ``values("pk")`` queryset. Call before the threads are deleted
    (the FK is SET_NULL, so afterwards the rows can no longer be found).
    """
    deleted, _ = Notification.objects.filter(
        type__in=_CONTENT_TYPES, thread_id__in=thread_ids
    ).delete()
    return deleted


def delete_for_comments(comment_ids) -> int:
    """Delete THREAD_COMMENT notifications about these comments (call before deleting them)."""
    deleted, _ = Notification.objects.filter(
        type=Notification.Type.THREAD_COMMENT, comment_id__in=comment_ids
    ).delete()
    return deleted


def delete_for_account(user) -> int:
    """Before an account is deleted: drop the like/comment notifications its content caused.

    Covers notifications about the account's threads, its comments, and the likes it gave
    (those rows cascade with the account). Notifications it *received* cascade on their own.
    """
    deleted, _ = Notification.objects.filter(
        Q(type__in=_CONTENT_TYPES, thread_id__in=Thread.objects.filter(user=user).values("pk"))
        | Q(
            type=Notification.Type.THREAD_COMMENT,
            comment_id__in=Comment.objects.filter(user=user).values("pk"),
        )
        | Q(type=Notification.Type.THREAD_LIKE, actor=user)
    ).delete()
    return deleted


def mark_read(user, notification_id: int) -> None:
    """Mark one of ``user``'s notifications read. Raises ``Http404`` for anyone else's id."""
    matched = Notification.objects.filter(pk=notification_id, recipient=user).update(is_read=True)
    if not matched:
        raise Http404("No such notification for this user.")


def mark_all_read(user) -> int:
    """Mark every unread notification of ``user`` read. Returns how many changed."""
    return Notification.objects.filter(recipient=user, is_read=False).update(is_read=True)
