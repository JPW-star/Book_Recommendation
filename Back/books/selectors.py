"""Book query helpers shared across apps (books, threads, recommendations, accounts).

Stable contract for wave 2 — other apps import these; extend, don't rename:

- ``with_book_stats(qs=None)`` → Book queryset annotated with
  ``rating_avg`` (float|None), ``rating_count``, ``threads_count`` (visible threads),
  ``shelf_count`` and ``popularity`` (threads*3 + shelf + ratings*2), with ``category`` joined.
  Uses correlated subqueries, so the number of SQL queries does not grow with the list length.

The rest of the module backs the ``/books/`` and shelf endpoints (spec §4.4). Every list
helper returns a queryset with a fixed number of queries and a deterministic order (an
``id`` tie-breaker is always last).
"""

from django.db.models import (
    Avg,
    Case,
    Count,
    F,
    FloatField,
    IntegerField,
    OuterRef,
    Prefetch,
    Q,
    Subquery,
    Value,
    When,
)
from django.db.models.functions import Length

from core.db import SubqueryCount
from threads.models import Thread

from .models import Book, Category, ShelfEntry


def with_book_stats(qs=None):
    qs = Book.objects.all() if qs is None else qs
    rated = ShelfEntry.objects.filter(book=OuterRef("pk"), rating__isnull=False)
    rating_avg = Subquery(
        rated.order_by().values("book").annotate(avg=Avg("rating")).values("avg")[:1],
        output_field=FloatField(),
    )
    return (
        qs.select_related("category")
        .annotate(
            rating_avg=rating_avg,
            rating_count=SubqueryCount(rated),
            threads_count=SubqueryCount(
                Thread.objects.filter(book=OuterRef("pk"), is_hidden=False)
            ),
            shelf_count=SubqueryCount(ShelfEntry.objects.filter(book=OuterRef("pk"))),
        )
        .annotate(popularity=F("threads_count") * 3 + F("shelf_count") + F("rating_count") * 2)
    )


# ---------------------------------------------------------------------------
# ordering
# ---------------------------------------------------------------------------
_PUBDATE_DESC = F("pubdate").desc(nulls_last=True)

#: "인기순" used by the list default, /books/top/ and the /books/featured/ fallback.
#: Aladin rank and publication date keep it meaningful while community data is empty.
POPULAR_ORDER = ("-popularity", "-customer_review_rank", _PUBDATE_DESC, "-id")

#: ``?ordering=`` value -> ORDER BY. Every entry ends with an ``id`` tie-breaker so pages
#: never overlap or skip rows.
BOOK_ORDERINGS = {
    "-popularity": POPULAR_ORDER,
    # community rating first (unrated books last), then the Aladin rank as a fallback signal
    "-rating": (
        F("rating_avg").desc(nulls_last=True),
        "-rating_count",
        "-customer_review_rank",
        "-id",
    ),
    "-pubdate": (_PUBDATE_DESC, "-id"),
    "title": ("title", "id"),
    "-customer_review_rank": ("-customer_review_rank", _PUBDATE_DESC, "-id"),
}
DEFAULT_BOOK_ORDERING = "-popularity"

MAX_SEARCH_TERMS = 5

#: Book columns the ``BookList`` shape never reads. Deferring the long text keeps the
#: ORDER BY sorter small (deep pages of the 10k catalogue were 4x slower with it).
LIST_DEFERRED_FIELDS = ("description", "subtitle")


def _for_list(qs):
    return with_book_stats(qs.defer(*LIST_DEFERRED_FIELDS))


def search_books(qs, search: str | None):
    """AND of whitespace-separated terms; each term icontains title, author or publisher."""
    for term in (search or "").split()[:MAX_SEARCH_TERMS]:
        qs = qs.filter(
            Q(title__icontains=term) | Q(author__icontains=term) | Q(publisher__icontains=term)
        )
    return qs


def book_list(*, search: str | None = None, category=None, ordering: str | None = None):
    """``GET /books/`` queryset (``BookListSerializer``). ``category`` is a Category or id."""
    qs = Book.objects.all()
    if category is not None:
        qs = qs.filter(category=category)
    qs = search_books(qs, search)
    order = BOOK_ORDERINGS[ordering or DEFAULT_BOOK_ORDERING]
    return _for_list(qs).order_by(*order)


def top_books(limit: int = 10) -> list[Book]:
    return list(_for_list(Book.objects.all()).order_by(*POPULAR_ORDER)[:limit])


def featured_books(limit: int = 3) -> list[Book]:
    """``is_featured`` books (most popular first), topped up with popular books to ``limit``."""
    books = list(_for_list(Book.objects.filter(is_featured=True)).order_by(*POPULAR_ORDER)[:limit])
    missing = limit - len(books)
    if missing > 0:
        rest = _for_list(Book.objects.exclude(pk__in=[b.pk for b in books]))
        books += list(rest.order_by(*POPULAR_ORDER)[:missing])
    return books


# ---------------------------------------------------------------------------
# autocomplete / categories
# ---------------------------------------------------------------------------
AUTOCOMPLETE_MIN_LENGTH = 2
AUTOCOMPLETE_MAX_LENGTH = 50
AUTOCOMPLETE_LIMIT = 8


def autocomplete(q: str | None, limit: int = AUTOCOMPLETE_LIMIT) -> list[Book]:
    """Up to ``limit`` books whose title or author contains ``q`` (no stats; one query).

    Ranking: title prefix > author prefix > title contains > author contains, then
    Aladin rank, shorter title, id. Returns ``[]`` for queries shorter than 2 characters.
    """
    q = " ".join((q or "").split())[:AUTOCOMPLETE_MAX_LENGTH]
    if len(q) < AUTOCOMPLETE_MIN_LENGTH:
        return []
    match_rank = Case(
        When(title__istartswith=q, then=Value(0)),
        When(author__istartswith=q, then=Value(1)),
        When(title__icontains=q, then=Value(2)),
        default=Value(3),
        output_field=IntegerField(),
    )
    qs = (
        Book.objects.filter(Q(title__icontains=q) | Q(author__icontains=q))
        .only("id", "title", "author", "cover")
        .annotate(match_rank=match_rank, title_length=Length("title"))
        .order_by("match_rank", "-customer_review_rank", "title_length", "id")
    )
    return list(qs[:limit])


def categories_with_counts():
    """Categories in display order, each annotated with ``book_count``."""
    return Category.objects.annotate(book_count=Count("books")).order_by("order", "id")


# ---------------------------------------------------------------------------
# detail
# ---------------------------------------------------------------------------
RATING_VALUES = (1, 2, 3, 4, 5)


def rating_distribution(book_id: int) -> dict[str, int]:
    """``{"1": n, ..., "5": n}`` (every key present) for one book, in one query."""
    rows = (
        ShelfEntry.objects.filter(book_id=book_id, rating__isnull=False)
        .order_by()
        .values("rating")
        .annotate(n=Count("id"))
    )
    counts = {row["rating"]: row["n"] for row in rows}
    return {str(value): counts.get(value, 0) for value in RATING_VALUES}


def book_detail(pk: int, user=None) -> Book:
    """Annotated book with ``rating_distribution`` and ``my_shelf`` attached.

    Raises ``Book.DoesNotExist``. ``my_shelf`` is the viewer's ShelfEntry or ``None``
    (always ``None`` for anonymous viewers).
    """
    book = with_book_stats().get(pk=pk)
    book.rating_distribution = rating_distribution(book.pk)
    book.my_shelf = None
    if user is not None and user.is_authenticated:
        book.my_shelf = ShelfEntry.objects.filter(user=user, book=book).first()
    return book


# ---------------------------------------------------------------------------
# shelf
# ---------------------------------------------------------------------------
def shelf_entries(user, status: str | None = None):
    """``user``'s shelf, newest update first, with each book carrying ``with_book_stats``."""
    qs = ShelfEntry.objects.filter(user=user)
    if status:
        qs = qs.filter(status=status)
    books = _for_list(Book.objects.all())
    return qs.prefetch_related(Prefetch("book", queryset=books)).order_by("-updated_at", "-id")
