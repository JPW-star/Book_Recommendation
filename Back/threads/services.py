"""Write-side thread/comment/like operations (spec §3, §4.5).

Each function wraps the row change, the gamification hook and the notification in one
``transaction.atomic`` block. Delete hooks run BEFORE ``.delete()`` (they need the rows that
cascade away), so a create/delete loop can never farm reputation.
"""

import logging

from django.db import transaction

from gamification import services as gamification
from notifications.models import Notification
from notifications.services import notify

from .models import Comment, Thread, ThreadLike

logger = logging.getLogger(__name__)

_THREAD_EDITABLE_FIELDS = ("title", "content", "read_date")


# ---------------------------------------------------------------------------
# threads
# ---------------------------------------------------------------------------
def create_thread(user, *, book, title: str, content: str, read_date=None) -> Thread:
    with transaction.atomic():
        thread = Thread.objects.create(
            user=user, book=book, title=title, content=content, read_date=read_date
        )
        gamification.on_thread_created(thread)
    logger.info("thread %s created by user %s", thread.pk, user.pk)
    return thread


def update_thread(thread: Thread, **changes) -> Thread:
    """Update title/content/read_date only (the book and author are immutable)."""
    unknown = set(changes) - set(_THREAD_EDITABLE_FIELDS)
    if unknown:
        raise ValueError(f"Thread fields not editable: {sorted(unknown)}")
    if not changes:
        return thread
    for field, value in changes.items():
        setattr(thread, field, value)
    thread.save(update_fields=[*changes, "updated_at"])
    return thread


def delete_thread(thread: Thread) -> None:
    """Revoke the thread's points (and its likes'/comments' points), then delete it."""
    thread_id = thread.pk
    with transaction.atomic():
        gamification.on_thread_deleted(thread)
        thread.delete()
    logger.info("thread %s deleted", thread_id)


def like_thread(thread: Thread, user) -> bool:
    """Idempotent like. Returns True when a new like row was created."""
    with transaction.atomic():
        _, created = ThreadLike.objects.get_or_create(thread=thread, user=user)
        if created:
            gamification.on_thread_liked(thread, user)
            notify(thread.user, Notification.Type.THREAD_LIKE, actor=user, thread=thread)
    return created


def unlike_thread(thread: Thread, user) -> bool:
    """Idempotent unlike. Returns True when a like row was removed."""
    with transaction.atomic():
        deleted, _ = ThreadLike.objects.filter(thread=thread, user=user).delete()
        if deleted:
            gamification.on_thread_unliked(thread, user)
    return bool(deleted)


def like_count(thread: Thread) -> int:
    return ThreadLike.objects.filter(thread=thread).count()


# ---------------------------------------------------------------------------
# comments
# ---------------------------------------------------------------------------
def create_comment(thread: Thread, user, *, content: str) -> Comment:
    with transaction.atomic():
        comment = Comment.objects.create(thread=thread, user=user, content=content)
        gamification.on_comment_created(comment)
        notify(
            thread.user,
            Notification.Type.THREAD_COMMENT,
            actor=user,
            thread=thread,
            comment=comment,
        )
    return comment


def update_comment(comment: Comment, *, content: str) -> Comment:
    comment.content = content
    comment.save(update_fields=["content", "updated_at"])
    return comment


def delete_comment(comment: Comment) -> None:
    with transaction.atomic():
        gamification.on_comment_deleted(comment)
        comment.delete()
