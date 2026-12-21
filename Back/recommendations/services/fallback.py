"""Popularity fallback: no LLM, no vectors (spec §4.8 step 6).

Order: ``popularity`` (threads*3 + shelf + ratings*2), then Aladin ``customer_review_rank``.
"""

from collections.abc import Callable, Iterable

from books.models import Book
from books.selectors import with_book_stats

from ..datatypes import Pick
from ..retrieval.candidates import dedupe_by_title, normalize_title

POPULAR_ORDER = ("-popularity", "-customer_review_rank", "-id")


def popular_books(
    *,
    category_ids: Iterable[int] | None,
    exclude_ids: set[int],
    exclude_title_keys: set[str],
    limit: int,
) -> list[Book]:
    """Most popular books (annotated), one per title, excluding the given ids/titles."""
    if limit <= 0:
        return []
    queryset = with_book_stats()
    category_ids = list(category_ids or [])
    if category_ids:
        queryset = queryset.filter(category_id__in=category_ids)
    if exclude_ids:
        queryset = queryset.exclude(pk__in=exclude_ids)
    rows = list(queryset.order_by(*POPULAR_ORDER)[: limit * 4 + 20])
    return dedupe_by_title(rows, lambda book: book.title, seen=set(exclude_title_keys))[:limit]


def popular_reason(book: Book) -> str:
    category = book.category.name
    rating_avg = getattr(book, "rating_avg", None)
    rating_count = getattr(book, "rating_count", 0) or 0
    if rating_avg and rating_count >= 3:
        return f"평균 별점 {rating_avg:.1f}점으로 {category} 분야 독자들이 꾸준히 찾는 책이에요."
    if book.customer_review_rank >= 8:
        return f"독자 평점이 높은 {category} 분야의 인기 도서예요."
    return f"{category} 분야에서 많은 독자가 찾는 책이에요."


def fallback_picks(
    *,
    category_id: int | None,
    exclude_ids: set[int],
    exclude_title_keys: set[str],
    limit: int,
    reason: Callable[[Book], str] = popular_reason,
    widen: bool = True,
) -> list[Pick]:
    """Popular books of ``category_id``; widens to every category when it runs short."""
    exclude_ids = set(exclude_ids)
    exclude_title_keys = set(exclude_title_keys)
    books = popular_books(
        category_ids=[category_id] if category_id else None,
        exclude_ids=exclude_ids,
        exclude_title_keys=exclude_title_keys,
        limit=limit,
    )
    if widen and category_id and len(books) < limit:
        exclude_ids |= {book.pk for book in books}
        exclude_title_keys |= {normalize_title(book.title) for book in books}
        books += popular_books(
            category_ids=None,
            exclude_ids=exclude_ids,
            exclude_title_keys=exclude_title_keys,
            limit=limit - len(books),
        )
    return [Pick(book.pk, reason(book)) for book in books]
