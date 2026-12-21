"""Read-side helpers for notifications."""

from .models import Notification


def notifications_for(user, *, unread_only: bool = False):
    """``user``'s notifications, newest first, with actor/thread joined (fixed query count)."""
    qs = (
        Notification.objects.filter(recipient=user)
        .select_related("actor", "thread")
        .order_by("-created_at", "-pk")
    )
    if unread_only:
        qs = qs.filter(is_read=False)
    return qs


def unread_count(user) -> int:
    return Notification.objects.filter(recipient=user, is_read=False).count()
