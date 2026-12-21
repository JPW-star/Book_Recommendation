"""Turn ranked book ids into serializable books (``with_book_stats``, rank order kept)."""

from collections.abc import Iterable

from books.models import Book
from books.selectors import with_book_stats

from ..datatypes import Pick


def load_books_in_order(book_ids: Iterable[int]) -> list[Book]:
    """Annotated books in the given order; ids of deleted books are skipped. One query."""
    ordered = list(dict.fromkeys(book_ids))
    if not ordered:
        return []
    by_id = {book.pk: book for book in with_book_stats(Book.objects.filter(pk__in=ordered))}
    return [by_id[book_id] for book_id in ordered if book_id in by_id]


def rec_items(picks: Iterable[Pick]) -> list[dict]:
    """``[{"book": Book, "reason": str}]`` for ``RecItemSerializer``."""
    picks = list(picks)
    books = {book.pk: book for book in load_books_in_order(pick.book_id for pick in picks)}
    return [
        {"book": books[pick.book_id], "reason": pick.reason}
        for pick in picks
        if pick.book_id in books
    ]
