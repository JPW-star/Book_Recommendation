"""Read-side querysets for users (fixed query counts, no N+1).

Inactive (deactivated) users are invisible on public endpoints: their profile is 404 and
they are left out of rankings, follower/following lists and follower counts.
"""

from datetime import datetime

from django.db.models import BooleanField, Count, Exists, F, OuterRef, Prefetch, Value
from django.db.models.functions import ExtractMonth, TruncDate
from django.http import Http404
from django.utils import timezone

from books.models import Category, ShelfEntry
from core.db import SubqueryCount
from gamification.models import Badge, UserBadge
from notifications.models import Notification
from threads.models import Comment, Thread

from .models import Follow, User


def get_active_user_or_404(username: str, qs=None) -> User:
    """Resolve ``/users/<username>/`` to an active user, or raise ``Http404``.

    Exact match first, then a case-insensitive fallback (usernames are unique ignoring case,
    so ``/users/Alice/`` finds ``alice``). ``qs`` may carry annotations/prefetches.
    """
    qs = (qs if qs is not None else User.objects.all()).filter(is_active=True)
    user = qs.filter(username=username).first()
    if user is None:
        user = qs.filter(username__iexact=username).order_by("pk").first()
    if user is None:
        raise Http404("No active user with that username.")
    return user


def with_follow_counts(qs=None):
    """Annotate ``followers_count`` / ``followings_count`` (active counterparts only)."""
    qs = qs if qs is not None else User.objects.all()
    return qs.annotate(
        followers_count=SubqueryCount(
            Follow.objects.filter(following=OuterRef("pk"), follower__is_active=True)
        ),
        followings_count=SubqueryCount(
            Follow.objects.filter(follower=OuterRef("pk"), following__is_active=True)
        ),
    )


def followers_count(user) -> int:
    """Same number as the ``followers_count`` annotation, for a single user."""
    return Follow.objects.filter(following=user, follower__is_active=True).count()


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
            queryset=UserBadge.objects.only("id", "user_id", "badge_id", "acquired_at"),
        )
    )


def badge_board(user: User) -> list[Badge]:
    """Every badge (threshold, code order), each with ``acquired_at`` set to when ``user``
    earned it, or ``None`` if not yet (the profile greys those out).

    Two queries at most: all badges + the user's UserBadge rows (free when ``user`` comes
    from ``public_profile_queryset``, which prefetches ``user_badges``).
    """
    acquired = {ub.badge_id: ub.acquired_at for ub in user.user_badges.all()}
    badges = list(Badge.objects.order_by("threshold", "code"))
    for badge in badges:
        badge.acquired_at = acquired.get(badge.pk)
    return badges


# ---------------------------------------------------------------------------
# lists
# ---------------------------------------------------------------------------
def ranking_queryset(viewer=None):
    """Active non-staff users by reputation (desc); ties: earlier ``date_joined``, then id.

    Staff and superusers (operators, usually 0 points) are not ranked.
    """
    qs = (
        User.objects.filter(is_active=True, is_staff=False, is_superuser=False)
        .only("id", "username", "rank", "reputation", "date_joined")
        .order_by("-reputation", "date_joined", "pk")
    )
    return with_is_following(qs, viewer)


def followers_queryset(target: User, viewer=None):
    """Active users following ``target``, most recent follow first (``followed_at``)."""
    qs = (
        User.objects.filter(is_active=True, following_rels__following=target)
        .annotate(followed_at=F("following_rels__created_at"))
        .only("id", "username", "rank")
        .order_by("-followed_at", "-pk")
    )
    return with_is_following(qs, viewer)


def followings_queryset(target: User, viewer=None):
    """Active users ``target`` follows, most recent follow first (``followed_at``)."""
    qs = (
        User.objects.filter(is_active=True, follower_rels__follower=target)
        .annotate(followed_at=F("follower_rels__created_at"))
        .only("id", "username", "rank")
        .order_by("-followed_at", "-pk")
    )
    return with_is_following(qs, viewer)


# ---------------------------------------------------------------------------
# stats (GET /users/<username>/stats/)
# ---------------------------------------------------------------------------
STATS_MIN_YEAR = 1900


def _daily_counts(qs, tz) -> list[tuple[str, int]]:
    rows = (
        qs.annotate(day=TruncDate("created_at", tzinfo=tz))
        .values("day")
        .annotate(n=Count("pk"))
        .order_by("day")
    )
    return [(str(row["day"]), row["n"]) for row in rows]


def user_stats(user: User, year: int) -> dict:
    """Profile statistics for ``user`` (5 queries, independent of data size).

    * ``activity`` — ``{"YYYY-MM-DD": n}`` for days of ``year`` with activity (sparse), where
      n = visible threads + visible comments (on visible threads) the user wrote that day.
      Days are Asia/Seoul calendar days (TIME_ZONE), not UTC.
    * ``read_by_month`` — READ shelf entries whose ``finished_at`` is in ``year``; keys
      ``"1".."12"`` are always present.
    * ``genre_distribution`` — all-time READ entries per category, most read first:
      ``[{"category": {"id", "name"}, "count": n}]``.
    * ``shelf_counts`` — all-time ``{"WISH": n, "READING": n, "READ": n}`` (all keys present).
    """
    tz = timezone.get_default_timezone()
    start = datetime(year, 1, 1, tzinfo=tz)
    end = datetime(year + 1, 1, 1, tzinfo=tz)

    activity: dict[str, int] = {}
    threads = Thread.objects.filter(
        user=user, is_hidden=False, created_at__gte=start, created_at__lt=end
    )
    comments = Comment.objects.filter(
        user=user,
        is_hidden=False,
        thread__is_hidden=False,
        created_at__gte=start,
        created_at__lt=end,
    )
    for qs in (threads, comments):
        for day, n in _daily_counts(qs, tz):
            activity[day] = activity.get(day, 0) + n

    read_entries = ShelfEntry.objects.filter(user=user, status=ShelfEntry.Status.READ)

    read_by_month = {str(month): 0 for month in range(1, 13)}
    monthly = (
        read_entries.filter(finished_at__year=year)
        .annotate(month=ExtractMonth("finished_at"))
        .values("month")
        .annotate(n=Count("pk"))
        .order_by("month")
    )
    for row in monthly:
        read_by_month[str(row["month"])] = row["n"]

    genres = (
        read_entries.values("book__category_id", "book__category__name")
        .annotate(n=Count("pk"))
        .order_by("-n", "book__category__order", "book__category_id")
    )
    genre_distribution = [
        {
            "category": {"id": row["book__category_id"], "name": row["book__category__name"]},
            "count": row["n"],
        }
        for row in genres
    ]

    shelf_counts = dict.fromkeys(ShelfEntry.Status.values, 0)
    by_status = (
        ShelfEntry.objects.filter(user=user).values("status").annotate(n=Count("pk")).order_by()
    )
    for row in by_status:
        if row["status"] in shelf_counts:
            shelf_counts[row["status"]] = row["n"]

    return {
        "year": year,
        "activity": dict(sorted(activity.items())),
        "read_by_month": read_by_month,
        "genre_distribution": genre_distribution,
        "shelf_counts": shelf_counts,
    }
