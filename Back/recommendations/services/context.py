"""What we know about a reader: shelf, own threads, recommendation feedback, favorite genres.

Used to exclude books the reader already has and to personalize (curator prompt profile,
for-you taste vector). Loading costs a fixed 4 queries.
"""

import hashlib
import json
from dataclasses import dataclass, field

from books.models import ShelfEntry
from threads.models import Thread

from ..models import RecommendationFeedback
from ..prompts.curator import ReaderProfile
from ..retrieval.candidates import normalize_title

MAX_SEEDS = 50
LOVED_TITLES_IN_PROMPT = 5


class SeedKind:
    RATED = "RATED"  # rating >= 4
    READ = "READ"
    THREAD = "THREAD"
    READING = "READING"
    LIKED = "LIKED"  # thumbs-up on a recommendation
    WISH = "WISH"


# strongest first: the kind used in a for-you reason when a book has several signals
_KIND_PRIORITY = [
    SeedKind.RATED,
    SeedKind.READ,
    SeedKind.THREAD,
    SeedKind.READING,
    SeedKind.LIKED,
    SeedKind.WISH,
]


@dataclass(frozen=True)
class Seed:
    """A book that represents the reader's taste (for-you)."""

    book_id: int
    title: str
    category_id: int
    kind: str
    weight: float
    rating: int | None = None


@dataclass
class _Book:
    title: str
    category_id: int


@dataclass
class ReaderContext:
    user_id: int
    # (book_id, title, category_id, status, rating), most recently updated first
    shelf: list[tuple[int, str, int, str, int | None]] = field(default_factory=list)
    # (book_id, title, category_id), newest thread first
    thread_books: list[tuple[int, str, int]] = field(default_factory=list)
    liked: list[tuple[int, str, int]] = field(default_factory=list)
    disliked_ids: set[int] = field(default_factory=set)
    favorite_categories: list[tuple[int, str]] = field(default_factory=list)

    @property
    def has_activity(self) -> bool:
        return bool(self.shelf or self.thread_books or self.liked)

    @property
    def owned_ids(self) -> set[int]:
        return {row[0] for row in self.shelf} | {row[0] for row in self.thread_books}

    @property
    def exclude_ids(self) -> set[int]:
        """Books never to recommend: on the shelf, written about, or thumbed down."""
        return self.owned_ids | self.disliked_ids

    @property
    def exclude_title_keys(self) -> set[str]:
        """Other editions of the reader's books are excluded too."""
        titles = [row[1] for row in self.shelf] + [row[1] for row in self.thread_books]
        return {normalize_title(title) for title in titles}

    def profile(self) -> ReaderProfile:
        loved = [title for _, title, _, _, rating in self.shelf if rating and rating >= 4]
        return ReaderProfile(
            favorite_categories=tuple(name for _, name in self.favorite_categories),
            loved_titles=tuple(loved[:LOVED_TITLES_IN_PROMPT]),
        )

    def seeds(self) -> list[Seed]:
        """Weighted taste books (spec §4.8): READ or rated 4+ -> 2, READING/WISH -> 1,
        own threads -> 1, liked recommendations -> 1. Ratings 1-2 are not taste signals."""
        found: dict[int, tuple[_Book, list[tuple[str, float]], int | None]] = {}

        def add(book_id, title, category_id, kind, weight, rating=None):
            entry = found.setdefault(book_id, (_Book(title, category_id), [], rating))
            entry[1].append((kind, weight))

        for book_id, title, category_id, status, rating in self.shelf:
            if rating is not None and rating <= 2:
                continue
            if rating is not None and rating >= 4:
                add(book_id, title, category_id, SeedKind.RATED, 2.0, rating)
            elif status == ShelfEntry.Status.READ:
                add(book_id, title, category_id, SeedKind.READ, 2.0, rating)
            elif status == ShelfEntry.Status.READING:
                add(book_id, title, category_id, SeedKind.READING, 1.0, rating)
            else:
                add(book_id, title, category_id, SeedKind.WISH, 1.0, rating)
        low_rated = {row[0] for row in self.shelf if row[4] is not None and row[4] <= 2}
        for book_id, title, category_id in self.thread_books:
            if book_id not in low_rated:
                add(book_id, title, category_id, SeedKind.THREAD, 1.0)
        for book_id, title, category_id in self.liked:
            if book_id not in low_rated:
                add(book_id, title, category_id, SeedKind.LIKED, 1.0)

        seeds = []
        for book_id, (book, signals, rating) in list(found.items())[:MAX_SEEDS]:
            kind = min((kind for kind, _ in signals), key=_KIND_PRIORITY.index)
            weight = max(weight for _, weight in signals)
            seeds.append(Seed(book_id, book.title, book.category_id, kind, weight, rating))
        return seeds

    def signature(self) -> str:
        """Changes whenever an input of the personalized result changes (cache key part)."""
        payload = [
            sorted((row[0], row[3], row[4]) for row in self.shelf),
            sorted({row[0] for row in self.thread_books}),
            sorted({row[0] for row in self.liked}),
            sorted(self.disliked_ids),
            sorted(category_id for category_id, _ in self.favorite_categories),
        ]
        raw = json.dumps(payload, separators=(",", ":"), default=str)
        return hashlib.sha256(raw.encode()).hexdigest()[:24]


def load_reader_context(user) -> ReaderContext:
    context = ReaderContext(user_id=user.pk)
    context.shelf = list(
        ShelfEntry.objects.filter(user=user)
        .order_by("-updated_at", "-id")
        .values_list("book_id", "book__title", "book__category_id", "status", "rating")
    )
    seen: set[int] = set()
    for book_id, title, category_id in (
        Thread.objects.filter(user=user)
        .order_by("-created_at", "-id")
        .values_list("book_id", "book__title", "book__category_id")
    ):
        if book_id not in seen:
            seen.add(book_id)
            context.thread_books.append((book_id, title, category_id))

    latest: dict[int, tuple[str, int, int]] = {}
    for book_id, title, category_id, value in (
        RecommendationFeedback.objects.filter(user=user)
        .order_by("created_at", "id")
        .values_list("book_id", "book__title", "book__category_id", "value")
    ):
        latest.pop(book_id, None)  # keep the newest vote, newest last
        latest[book_id] = (title, category_id, value)
    for book_id, (title, category_id, value) in reversed(latest.items()):
        if value > 0:
            context.liked.append((book_id, title, category_id))
        else:
            context.disliked_ids.add(book_id)

    context.favorite_categories = list(
        user.favorite_categories.order_by("order", "id").values_list("id", "name")
    )
    return context
