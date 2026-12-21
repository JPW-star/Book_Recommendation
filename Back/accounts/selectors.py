"""Read-side querysets for users (fixed query counts, no N+1)."""

from django.db.models import BooleanField, Count, Exists, OuterRef, Prefetch, Value

from books.models import Category, ShelfEntry
from core.db import SubqueryCount
from gamification.models import UserBadge
from notifications.models import Notification
from threads.models import Thread

from .models import Follow, User


def with_follow_counts(qs=None):
    qs = qs if qs is not None else User.objects.all()
    return qs.annotate(
        followers_count=SubqueryCount(Follow.objects.filter(following=OuterRef("pk"))),
        followings_count=SubqueryCount(Follow.objects.filter(follower=OuterRef("pk"))),
    )


def with_is_following(qs, viewer):
    """Annotate ``is_following``: does ``viewer`` follow each row?"""
    if viewer is None or not viewer.is_authenticated:
        return qs.annotate(is_following=Value(False, output_field=BooleanField()))
    return qs.annotate(
        is_following=Exists(Follow.objects.filter(follower_id=viewer.pk, following=OuterRef("pk")))
    )


def categories_with_book_count():
    return Category.objects.annotate(book_count=Count("books")).order_by("order", "id")


def me_queryset():
    """Users annotated for the ``Me`` serializer."""
    return (
        with_follow_counts()
        .annotate(
            unread_notifications=SubqueryCount(
                Notification.objects.filter(recipient=OuterRef("pk"), is_read=False)
            ),
        )
        .prefetch_related(Prefetch("favorite_categories", queryset=categories_with_book_count()))
    )


def get_me(user) -> User:
    return me_queryset().get(pk=user.pk)


def public_profile_queryset(viewer=None):
    """Users annotated for the ``UserPublic`` serializer (badges prefetched)."""
    qs = with_follow_counts().annotate(
        threads_count=SubqueryCount(Thread.objects.filter(user=OuterRef("pk"), is_hidden=False)),
        read_count=SubqueryCount(
            ShelfEntry.objects.filter(user=OuterRef("pk"), status=ShelfEntry.Status.READ)
        ),
    )
    qs = with_is_following(qs, viewer)
    return qs.prefetch_related(
        Prefetch(
            "user_badges",
            queryset=UserBadge.objects.select_related("badge").order_by("acquired_at"),
        )
    )
