"""Read-side querysets for threads and comments (spec §4.5).

Every list queryset here is annotated with correlated subqueries / ``Exists`` so the number of
SQL queries never depends on the page length (the old feed needed ~6 queries per thread).

Visibility rule (spec §4.5): ``is_hidden`` threads/comments are invisible to everyone but staff.
Hidden comments of a visible thread are excluded from ``comment_count`` for every viewer.
"""

from datetime import timedelta

from django.db.models import BooleanField, Exists, OuterRef, Q, QuerySet, Subquery, Value
from django.db.models.functions import Substr
from django.utils import timezone

from accounts.models import Follow
from books.models import ShelfEntry
from core.db import SubqueryCount

from .models import Comment, Thread, ThreadLike

# ThreadList.excerpt is 200 characters after whitespace collapsing; read a little more than that
# from the database so collapsing runs of spaces/newlines rarely leaves the excerpt short.
EXCERPT_LENGTH = 200
_EXCERPT_SOURCE_LENGTH = 1000

TOP_THREADS_LIMIT = 5
TOP_THREADS_WINDOW_DAYS = 30

ORDERING_NEWEST = "-created_at"
ORDERING_POPULAR = "-like_count"
ORDERINGS = {
    ORDERING_NEWEST: ("-created_at", "-id"),
    ORDERING_POPULAR: ("-like_count", "-created_at", "-id"),
}


def is_staff(viewer) -> bool:
    return bool(viewer is not None and viewer.is_authenticated and viewer.is_staff)


def _is_authenticated(viewer) -> bool:
    return bool(viewer is not None and viewer.is_authenticated)


# ---------------------------------------------------------------------------
# threads
# ---------------------------------------------------------------------------
def visible_threads(viewer) -> QuerySet[Thread]:
    """Threads ``viewer`` may see: hidden ones only for staff."""
    qs = Thread.objects.all()
    if not is_staff(viewer):
        qs = qs.filter(is_hidden=False)
    return qs


def _with_thread_stats(qs: QuerySet[Thread], viewer) -> QuerySet[Thread]:
    if _is_authenticated(viewer):
        is_liked = Exists(ThreadLike.objects.filter(thread=OuterRef("pk"), user_id=viewer.pk))
    else:
        is_liked = Value(False, output_field=BooleanField())
    return qs.select_related("user", "book").annotate(
        like_count=SubqueryCount(ThreadLike.objects.filter(thread=OuterRef("pk"))),
        comment_count=SubqueryCount(Comment.objects.filter(thread=OuterRef("pk"), is_hidden=False)),
        is_liked=is_liked,
    )


def thread_list_queryset(viewer, qs: QuerySet[Thread] | None = None) -> QuerySet[Thread]:
    """``ThreadList`` rows: user/book joined, like/comment counts, ``is_liked``, excerpt source.

    ``content`` is deferred; ``content_head`` carries the first characters for ``excerpt``.
    """
    qs = visible_threads(viewer) if qs is None else qs
    return (
        _with_thread_stats(qs, viewer)
        .annotate(content_head=Substr("content", 1, _EXCERPT_SOURCE_LENGTH))
        .defer("content")
    )


def thread_detail_queryset(viewer) -> QuerySet[Thread]:
    """``ThreadDetail`` rows: list stats + ``my_rating`` (the AUTHOR's rating of the book)."""
    author_rating = ShelfEntry.objects.filter(
        user_id=OuterRef("user_id"), book_id=OuterRef("book_id")
    ).values("rating")[:1]
    return _with_thread_stats(visible_threads(viewer), viewer).annotate(
        my_rating=Subquery(author_rating)
    )


def filter_threads(
    qs: QuerySet[Thread],
    *,
    viewer=None,
    book: int | None = None,
    username: str | None = None,
    following: bool = False,
    search: str | None = None,
) -> QuerySet[Thread]:
    """Apply the ``GET /threads/`` filters. ``following`` requires an authenticated viewer."""
    if book is not None:
        qs = qs.filter(book_id=book)
    if username:
        qs = qs.filter(user__username__iexact=username)
    if following:
        if not _is_authenticated(viewer):
            raise ValueError("following feed needs an authenticated viewer")
        qs = qs.filter(
            user_id__in=Follow.objects.filter(follower_id=viewer.pk).values("following_id")
        )
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(content__icontains=search))
    return qs


def order_threads(qs: QuerySet[Thread], ordering: str = ORDERING_NEWEST) -> QuerySet[Thread]:
    return qs.order_by(*ORDERINGS.get(ordering, ORDERINGS[ORDERING_NEWEST]))


def top_threads(viewer, *, limit: int = TOP_THREADS_LIMIT) -> list[Thread]:
    """Most-liked threads written in the last 30 days (ties: newest first).

    When fewer than ``limit`` threads were written in that window, the rest is filled with the
    most-liked threads of all time. At most two queries.
    """
    base = order_threads(thread_list_queryset(viewer), ORDERING_POPULAR)
    since = timezone.now() - timedelta(days=TOP_THREADS_WINDOW_DAYS)
    picked = list(base.filter(created_at__gte=since)[:limit])
    if len(picked) < limit:
        picked += list(base.exclude(pk__in=[t.pk for t in picked])[: limit - len(picked)])
    return picked


# ---------------------------------------------------------------------------
# comments
# ---------------------------------------------------------------------------
def visible_comments(viewer) -> QuerySet[Comment]:
    """Comments ``viewer`` may see: for non-staff, the comment and its thread are not hidden."""
    qs = Comment.objects.all()
    if not is_staff(viewer):
        qs = qs.filter(is_hidden=False, thread__is_hidden=False)
    return qs


def comment_list_queryset(viewer, thread: Thread) -> QuerySet[Comment]:
    """Comments of ``thread``, oldest first, author joined."""
    return (
        visible_comments(viewer)
        .filter(thread=thread)
        .select_related("user")
        .order_by("created_at", "id")
    )
