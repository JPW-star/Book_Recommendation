"""Candidate retrieval and cleanup (spec §4.8 steps 3-4).

- :func:`search_with_category_preference` boosts same-category vectors and widens to the
  whole collection when the category alone gives fewer than ``k`` hits.
- :func:`select_candidates` drops books that are gone from the DB, books the reader already
  has (shelf, own threads, thumbs-down) and other editions of the same title.
"""

import re
import unicodedata
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from books.models import Book

from .vector_store import VectorStore

CATEGORY_BOOST = 0.1

_SUBTITLE_SPLIT_RE = re.compile(r"\s+[-–—:]\s+")
_BRACKETS_RE = re.compile(r"[(\[{<【〈《「『][^)\]}>】〉》」』]*[)\]}>】〉》」』]")
_EDITION_RE = re.compile(
    r"개정\s*증보판|개정판|증보판|특별판|한정판|기념판|보급판|합본|완전판|무삭제판|애장판"
    r"|리커버|양장본|반양장|양장|큰\s*글자책|큰\s*글씨책|큰\s*글씨|에디션|edition",
    re.IGNORECASE,
)
_NON_WORD_RE = re.compile(r"[^0-9a-z가-힣]+")


def normalize_title(title: str | None) -> str:
    """Key that is equal for editions of the same book.

    ``"아몬드 (양장)"``, ``"아몬드 - 손원평 장편소설"`` and ``"아몬드(리커버 특별판)"`` all map
    to ``"아몬드"``; volume numbers outside brackets are kept (``"토지 1"`` != ``"토지 2"``).
    """
    raw = unicodedata.normalize("NFKC", title or "").lower()
    text = _SUBTITLE_SPLIT_RE.split(raw, maxsplit=1)[0]
    text = _BRACKETS_RE.sub(" ", text)
    text = _EDITION_RE.sub(" ", text)
    key = _NON_WORD_RE.sub("", text)
    return key or _NON_WORD_RE.sub("", raw)


def dedupe_by_title[ItemT](
    items: Iterable[ItemT],
    title_of: Callable[[ItemT], str],
    *,
    seen: set[str] | None = None,
) -> list[ItemT]:
    """Keep the first item per normalized title; ``seen`` (mutated) pre-excludes titles."""
    seen = set() if seen is None else seen
    out = []
    for item in items:
        key = normalize_title(title_of(item))
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


@dataclass(frozen=True)
class ScoredHit:
    book_id: int
    score: float
    same_category: bool = False


@dataclass(frozen=True)
class SearchResult:
    hits: list[ScoredHit]
    widened: bool


def search_with_category_preference(
    store: VectorStore,
    vector,
    *,
    category_id: int | None,
    k: int,
) -> SearchResult:
    """Rank by cosine similarity; same-category books get ``CATEGORY_BOOST``."""
    if category_id is None:
        hits = [ScoredHit(h.book_id, h.similarity) for h in store.query(vector, n=k)]
        return SearchResult(hits=hits, widened=False)

    scored: dict[int, ScoredHit] = {}
    preferred = store.query(vector, n=k, where={"category_id": category_id})
    for hit in preferred:
        scored[hit.book_id] = ScoredHit(hit.book_id, hit.similarity + CATEGORY_BOOST, True)

    widened = len(preferred) < k
    if widened:
        for hit in store.query(vector, n=k):
            if hit.book_id in scored:
                continue
            same = hit.metadata.get("category_id") == category_id
            boost = CATEGORY_BOOST if same else 0.0
            scored[hit.book_id] = ScoredHit(hit.book_id, hit.similarity + boost, same)

    hits = sorted(scored.values(), key=lambda h: (-h.score, h.book_id))
    return SearchResult(hits=hits, widened=widened)


def select_candidates(
    book_ids: Iterable[int],
    *,
    exclude_ids: set[int],
    exclude_title_keys: set[str],
    limit: int,
) -> list[Book]:
    """Books for ``book_ids`` in the given order, cleaned and cut to ``limit``."""
    ordered = [book_id for book_id in dict.fromkeys(book_ids) if book_id not in exclude_ids]
    if not ordered or limit <= 0:
        return []
    books = (
        Book.objects.filter(pk__in=ordered)
        .select_related("category")
        .only("id", "title", "author", "description", "category_id", "category__name")
    )
    by_id = {book.pk: book for book in books}
    existing = [by_id[book_id] for book_id in ordered if book_id in by_id]
    unique = dedupe_by_title(existing, lambda book: book.title, seen=set(exclude_title_keys))
    return unique[:limit]
