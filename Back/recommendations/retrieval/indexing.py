"""Build and inspect the book vector index (``embed_books`` / ``vector_health``).

The document embedded for a book is its title, subtitle, author, category and a trimmed
description. A SHA-256 of that document is stored as ``content_hash`` so re-runs only embed
books whose text changed, and vectors whose book no longer exists are pruned.
"""

import hashlib
import logging
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field

from django.utils import timezone

from books.models import Book
from core.utils import collapse_whitespace, truncate

from ..clients import Embedder
from ..errors import AIError, AINotConfigured, EmbeddingModelMismatch
from .candidates import normalize_title
from .vector_store import VectorStore

logger = logging.getLogger(__name__)

DESCRIPTION_LIMIT = 1000
MAX_CONSECUTIVE_FAILURES = 3

_BOOK_FIELDS = ("id", "title", "subtitle", "author", "description", "category_id", "category__name")


def book_document(book: Book) -> str:
    lines = [f"제목: {collapse_whitespace(book.title)}"]
    if book.subtitle:
        lines.append(f"부제: {collapse_whitespace(book.subtitle)}")
    lines.append(f"저자: {collapse_whitespace(book.author)}")
    lines.append(f"분류: {book.category.name}")
    description = collapse_whitespace(book.description)
    if description:
        lines.append(f"소개: {truncate(description, DESCRIPTION_LIMIT)}")
    return "\n".join(lines)


def content_hash(document: str) -> str:
    return hashlib.sha256(document.encode("utf-8")).hexdigest()[:32]


def vector_metadata(book: Book, digest: str) -> dict:
    return {
        "book_id": book.pk,
        "category_id": book.category_id,
        "title_key": normalize_title(book.title),
        "content_hash": digest,
    }


def iter_books(batch_size: int = 500) -> Iterator[Book]:
    """Every book in ``id`` order (stable batches across runs)."""
    queryset = Book.objects.select_related("category").only(*_BOOK_FIELDS).order_by("id")
    yield from queryset.iterator(chunk_size=max(batch_size, 100))


# ---------------------------------------------------------------------------
# sync
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class BatchFailure:
    first_id: int
    last_id: int
    size: int
    reason: str
    status_code: int | None = None


@dataclass
class SyncReport:
    model: str
    total_books: int = 0
    embedded: int = 0
    unchanged: int = 0
    pruned: int = 0
    rebuilt: bool = False
    dry_run: bool = False
    aborted: bool = False
    failures: list[BatchFailure] = field(default_factory=list)

    @property
    def failed_books(self) -> int:
        return sum(failure.size for failure in self.failures)


class IndexingAborted(Exception):
    """Stopped early (auth error, repeated failures, dimension change). Carries the report."""

    def __init__(self, message: str, report: SyncReport):
        super().__init__(message)
        self.report = report


class _Sync:
    def __init__(self, *, store, embedder, model, batch_size, dry_run, dimension, notify):
        self.store = store
        self.embedder = embedder
        self.model = model
        self.batch_size = batch_size
        self.dry_run = dry_run
        self.dimension = dimension
        self.notify = notify
        self.pending: list[tuple[Book, str, str]] = []
        self.consecutive_failures = 0

    def add(self, report: SyncReport, book: Book, document: str, digest: str) -> None:
        self.pending.append((book, document, digest))
        if len(self.pending) >= self.batch_size:
            self.flush(report)

    def flush(self, report: SyncReport) -> None:
        if not self.pending:
            return
        batch, self.pending = self.pending, []
        first_id, last_id = batch[0][0].pk, batch[-1][0].pk
        if self.dry_run:
            report.embedded += len(batch)
            return
        try:
            vectors = self.embedder.embed([document for _, document, _ in batch])
        except AIError as exc:
            self._record_failure(report, exc, first_id, last_id, len(batch))
            return
        self.consecutive_failures = 0
        self._check_dimension(report, len(vectors[0]))
        self.store.upsert(
            [book.pk for book, _, _ in batch],
            vectors,
            [vector_metadata(book, digest) for book, _, digest in batch],
        )
        report.embedded += len(batch)
        self.notify(f"  저장: id {first_id}~{last_id} ({len(batch)}권), 누적 {report.embedded}권")

    def _record_failure(self, report, exc: AIError, first_id, last_id, size) -> None:
        report.failures.append(BatchFailure(first_id, last_id, size, exc.reason, exc.status_code))
        self.consecutive_failures += 1
        self.notify(f"  실패: id {first_id}~{last_id} ({size}권) - {exc.reason}")
        if isinstance(exc, AINotConfigured) or getattr(exc, "is_auth_error", False):
            report.aborted = True
            raise IndexingAborted("API 인증에 실패해 중단했습니다.", report) from exc
        if self.consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
            report.aborted = True
            raise IndexingAborted(
                f"{MAX_CONSECUTIVE_FAILURES}개 배치가 연속으로 실패해 중단했습니다.", report
            ) from exc

    def _check_dimension(self, report: SyncReport, dimension: int) -> None:
        if self.dimension is None:
            self.dimension = dimension
            self.store.ensure_collection(embedding_model=self.model, dimension=dimension)
        elif dimension != self.dimension:
            report.aborted = True
            raise IndexingAborted(
                f"임베딩 차원이 바뀌었습니다({self.dimension} -> {dimension}). "
                "--rebuild로 다시 만드세요.",
                report,
            )


def sync_index(
    *,
    store: VectorStore,
    embedder: Embedder | None,
    model: str,
    rebuild: bool = False,
    batch_size: int = 100,
    dry_run: bool = False,
    progress: Callable[[str], None] | None = None,
) -> SyncReport:
    """Embed new/changed books, prune vectors of deleted books, record the model.

    ``embedder`` may be ``None`` only for ``dry_run``. Raises :class:`EmbeddingModelMismatch`
    when the collection was built with another model (unless ``rebuild``) and
    :class:`IndexingAborted` when it has to stop early.
    """
    notify = progress or (lambda message: None)
    report = SyncReport(model=model, rebuilt=rebuild, dry_run=dry_run)
    if not dry_run and embedder is None:
        raise AINotConfigured()

    info = store.info()
    if info.exists and info.embedding_model and info.embedding_model != model and not rebuild:
        raise EmbeddingModelMismatch()

    existing: dict[int, dict] = {}
    if rebuild:
        if not dry_run:
            store.drop()
    elif info.exists:
        existing = store.all_metadata()

    sync = _Sync(
        store=store,
        embedder=embedder,
        model=model,
        batch_size=batch_size,
        dry_run=dry_run,
        dimension=info.dimension if info.exists and not rebuild else None,
        notify=notify,
    )
    seen_ids: set[int] = set()
    for book in iter_books(batch_size):
        report.total_books += 1
        seen_ids.add(book.pk)
        document = book_document(book)
        digest = content_hash(document)
        if existing.get(book.pk, {}).get("content_hash") == digest:
            report.unchanged += 1
            continue
        sync.add(report, book, document, digest)
    sync.flush(report)

    orphans = sorted(set(existing) - seen_ids)
    if orphans:
        report.pruned = len(orphans) if dry_run else store.delete(orphans)
        notify(f"  정리: 삭제된 도서의 벡터 {report.pruned}개")

    if not dry_run and store.info().exists:
        store.update_metadata(
            embedding_model=model,
            updated_at=timezone.now().isoformat(timespec="seconds"),
            book_count=report.total_books,
        )
    return report


# ---------------------------------------------------------------------------
# health
# ---------------------------------------------------------------------------
@dataclass
class IndexHealth:
    exists: bool
    collection: str
    location: str
    configured_model: str
    collection_model: str | None
    dimension: int | None
    vector_count: int
    book_count: int = 0
    missing_ids: list[int] = field(default_factory=list)
    stale_ids: list[int] = field(default_factory=list)
    orphan_ids: list[int] = field(default_factory=list)

    @property
    def model_matches(self) -> bool:
        return self.collection_model == self.configured_model

    @property
    def healthy(self) -> bool:
        return (
            self.exists
            and self.model_matches
            and not self.missing_ids
            and not self.stale_ids
            and not self.orphan_ids
        )


def inspect_index(store: VectorStore, configured_model: str) -> IndexHealth:
    """Compare the collection with the DB (no API calls)."""
    info = store.info()
    stored = store.all_metadata() if info.exists else {}
    health = IndexHealth(
        exists=info.exists,
        collection=store.name,
        location=store.location,
        configured_model=configured_model,
        collection_model=info.embedding_model,
        dimension=info.dimension,
        vector_count=info.count,
    )
    seen: set[int] = set()
    for book in iter_books():
        health.book_count += 1
        seen.add(book.pk)
        metadata = stored.get(book.pk)
        if metadata is None:
            health.missing_ids.append(book.pk)
        elif metadata.get("content_hash") != content_hash(book_document(book)):
            health.stale_ids.append(book.pk)
    health.orphan_ids = sorted(set(stored) - seen)
    return health
