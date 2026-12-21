"""``GET /recommendations/for-you/``: up to 12 books from the reader's taste vector (no LLM).

Taste vector = weighted mean of the stored embeddings of the reader's seed books (see
``ReaderContext.seeds``). Each result's reason names the seed it is closest to. Without
vectors (or seeds) it uses the popular books of the reader's most-read categories, then of
``favorite_categories``, then overall.

Cached per user for 10 minutes; the key includes a signature of the reader's shelf, threads,
feedback and favorite genres, so any change there is visible immediately.
"""

import logging
from collections import Counter
from collections.abc import Callable

import numpy as np
from django.core.cache import cache

from books.models import Book
from core.utils import truncate

from .. import conf
from ..datatypes import Pick
from ..errors import AIError, VectorStoreEmpty
from ..retrieval.candidates import normalize_title, select_candidates
from ..retrieval.vector_store import get_vector_store
from .context import ReaderContext, Seed, SeedKind, load_reader_context
from .fallback import popular_books

logger = logging.getLogger(__name__)

MAX_SEARCH_K = 300
TOP_CATEGORIES = 3
_TITLE_IN_REASON = 30

_SEED_TEMPLATES = {
    SeedKind.RATED: "별점 {rating}점을 주신 『{title}』 같은 책을 좋아하신다면 마음에 드실 거예요.",
    SeedKind.READ: "다 읽으신 『{title}』 다음에 읽기 좋은 책이에요.",
    SeedKind.THREAD: "기록을 남기신 『{title}』 같은 책을 좋아하신다면 마음에 드실 거예요.",
    SeedKind.READING: "지금 읽고 계신 『{title}』 같은 결의 책이에요.",
    SeedKind.LIKED: "추천에서 좋아요를 누르신 『{title}』 같은 결의 책이에요.",
    SeedKind.WISH: "읽고 싶은 책으로 담아 두신 『{title}』 같은 결의 책이에요.",
}


def seed_reason(seed: Seed) -> str:
    title = truncate(seed.title, _TITLE_IN_REASON)
    return _SEED_TEMPLATES[seed.kind].format(title=title, rating=seed.rating or "")


def _unit(vector: np.ndarray) -> np.ndarray:
    norm = float(np.linalg.norm(vector))
    return vector / norm if norm else vector


class _Collector:
    """Accumulates picks while keeping ids and titles unique."""

    def __init__(self, reader: ReaderContext, limit: int):
        self.limit = limit
        self.picks: list[Pick] = []
        self.exclude_ids = set(reader.exclude_ids)
        self.exclude_title_keys = set(reader.exclude_title_keys)

    @property
    def remaining(self) -> int:
        return self.limit - len(self.picks)

    def add(self, book: Book, reason: str) -> None:
        if self.remaining <= 0:
            return
        self.picks.append(Pick(book.pk, reason))
        self.exclude_ids.add(book.pk)
        self.exclude_title_keys.add(normalize_title(book.title))

    def add_popular(self, category_ids: list[int] | None, reason: Callable[[Book], str]) -> None:
        if self.remaining <= 0:
            return
        for book in popular_books(
            category_ids=category_ids,
            exclude_ids=self.exclude_ids,
            exclude_title_keys=self.exclude_title_keys,
            limit=self.remaining,
        ):
            self.add(book, reason(book))


def _add_taste_picks(collector: _Collector, seeds: list[Seed]) -> None:
    store = get_vector_store()
    info = store.info()
    if not info.exists or info.count == 0:
        raise VectorStoreEmpty()
    vectors = store.get_embeddings(seed.book_id for seed in seeds)
    usable = [seed for seed in seeds if seed.book_id in vectors]
    if not usable:
        return
    matrix = np.vstack([_unit(vectors[seed.book_id]) for seed in usable])
    weights = np.array([seed.weight for seed in usable])
    taste = _unit((matrix * weights[:, None]).sum(axis=0) / weights.sum())

    k = min(collector.limit * 3 + len(collector.exclude_ids), MAX_SEARCH_K)
    hits = store.query(taste, n=k, include_embeddings=True)
    hit_vectors = {hit.book_id: hit.embedding for hit in hits}
    books = select_candidates(
        [hit.book_id for hit in hits],
        exclude_ids=collector.exclude_ids,
        exclude_title_keys=collector.exclude_title_keys,
        limit=collector.remaining,
    )
    for book in books:
        vector = hit_vectors.get(book.pk)
        if vector is not None and len(vector):
            closest = usable[int(np.argmax(matrix @ _unit(vector)))]
        else:
            closest = max(usable, key=lambda seed: seed.weight)
        collector.add(book, seed_reason(closest))


def _top_categories(seeds: list[Seed]) -> list[int]:
    weights: Counter[int] = Counter()
    for seed in seeds:
        weights[seed.category_id] += seed.weight
    return [category_id for category_id, _ in weights.most_common(TOP_CATEGORIES)]


def compute_for_you(reader: ReaderContext) -> list[Pick]:
    collector = _Collector(reader, conf.FOR_YOU_LIMIT)
    seeds = reader.seeds()
    if seeds:
        try:
            _add_taste_picks(collector, seeds)
        except AIError as exc:
            logger.info("for-you without vectors for user %s: %s", reader.user_id, exc.reason)
        collector.add_popular(
            _top_categories(seeds),
            lambda book: f"자주 담으신 {book.category.name} 분야의 인기 도서예요.",
        )
    favorite_ids = [category_id for category_id, _ in reader.favorite_categories]
    if favorite_ids:
        collector.add_popular(
            favorite_ids,
            lambda book: f"관심 장르로 고르신 {book.category.name} 분야에서 사랑받는 책이에요.",
        )
    collector.add_popular(None, lambda book: "지금 많은 독자가 찾는 책이에요.")
    return collector.picks


def for_you(user) -> list[Pick]:
    reader = load_reader_context(user)
    key = f"rec:for-you:v1:{user.pk}:{reader.signature()}"
    cached = cache.get(key)
    if cached is not None:
        return [Pick(book_id, reason) for book_id, reason in cached]
    picks = compute_for_you(reader)
    cache.set(key, [(pick.book_id, pick.reason) for pick in picks], conf.FOR_YOU_CACHE_TTL)
    return picks
