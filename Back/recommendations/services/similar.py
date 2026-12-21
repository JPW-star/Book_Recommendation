"""``GET /books/{id}/similar/``: nearest stored vectors, no LLM and no API key needed.

Excludes the book itself and its other editions; tops up (or falls back entirely) with the
most popular books of the same category. Result ids are cached per book.
"""

import logging

from django.core.cache import cache

from books.models import Book

from .. import conf
from ..errors import AIError
from ..retrieval.candidates import normalize_title, select_candidates
from ..retrieval.vector_store import get_vector_store
from .fallback import popular_books

logger = logging.getLogger(__name__)


def cache_key(book_id: int) -> str:
    return f"rec:similar:v1:{book_id}"


def _vector_neighbours(book: Book, exclude_title_keys: set[str]) -> list[Book]:
    store = get_vector_store()
    vector = store.get_embeddings([book.pk]).get(book.pk)
    if vector is None:
        return []
    hits = store.query(vector, n=conf.SIMILAR_LIMIT * 3 + 1)
    return select_candidates(
        [hit.book_id for hit in hits],
        exclude_ids={book.pk},
        exclude_title_keys=exclude_title_keys,
        limit=conf.SIMILAR_LIMIT,
    )


def similar_book_ids(book: Book) -> list[int]:
    key = cache_key(book.pk)
    cached = cache.get(key)
    if cached is not None:
        return cached

    title_keys = {normalize_title(book.title)}
    neighbours: list[Book] = []
    try:
        neighbours = _vector_neighbours(book, title_keys)
    except AIError as exc:
        logger.info("similar books fallback for book %s: %s", book.pk, exc.reason)

    ids = [neighbour.pk for neighbour in neighbours]
    if len(ids) < conf.SIMILAR_LIMIT:
        title_keys |= {normalize_title(neighbour.title) for neighbour in neighbours}
        ids += [
            popular.pk
            for popular in popular_books(
                category_ids=[book.category_id],
                exclude_ids={book.pk, *ids},
                exclude_title_keys=title_keys,
                limit=conf.SIMILAR_LIMIT - len(ids),
            )
        ]
    ttl = conf.SIMILAR_CACHE_TTL if neighbours else conf.SIMILAR_FALLBACK_CACHE_TTL
    cache.set(key, ids, ttl)
    return ids
