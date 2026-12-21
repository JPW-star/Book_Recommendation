"""Chroma-backed book vector store (process singleton).

One vector per book, id ``str(book.id)``, cosine space. Per-vector metadata::

    {"book_id": int, "category_id": int, "title_key": str, "content_hash": str}

Collection metadata records how the vectors were made, so a query embedded with another
model is never compared against them::

    {"embedding_model": str, "dimension": int, "schema_version": int, "updated_at": iso str}

Read paths never create anything on disk: when ``AI_VECTOR_DIR`` or the collection does not
exist the store simply reports ``exists=False``. Chroma failures surface as
:class:`~recommendations.errors.VectorStoreError` so callers can fall back.

Note: Chroma's local persistent mode is not multi-process safe. Run ``embed_books`` while the
API server is stopped (or restart it afterwards).
"""

import logging
import threading
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import chromadb
import numpy as np
from chromadb.api import ClientAPI
from chromadb.config import Settings as ChromaSettings
from chromadb.errors import NotFoundError

from .. import conf
from ..errors import VectorStoreError

logger = logging.getLogger(__name__)

SCHEMA_VERSION = 1
_DISTANCE_SPACE = "cosine"
_PAGE_SIZE = 1000


@dataclass(frozen=True)
class StoreInfo:
    exists: bool
    count: int = 0
    embedding_model: str | None = None
    dimension: int | None = None


@dataclass(frozen=True)
class VectorHit:
    book_id: int
    distance: float
    metadata: dict = field(default_factory=dict)
    embedding: np.ndarray | None = None

    @property
    def similarity(self) -> float:
        return 1.0 - self.distance


def _chroma_settings() -> ChromaSettings:
    return ChromaSettings(anonymized_telemetry=False, allow_reset=True)


class VectorStore:
    def __init__(
        self,
        client_factory: Callable[[], ClientAPI],
        name: str,
        *,
        path: Path | None = None,
    ):
        self._client_factory = client_factory
        self._client = None
        self._lock = threading.Lock()
        self.name = name
        self.path = path

    # -- construction ---------------------------------------------------------------
    @classmethod
    def persistent(cls, path: Path, name: str) -> "VectorStore":
        path = Path(path)
        return cls(
            lambda: chromadb.PersistentClient(path=str(path), settings=_chroma_settings()),
            name,
            path=path,
        )

    @classmethod
    def ephemeral(cls, name: str) -> "VectorStore":
        """In-memory store (tests). Ephemeral clients share state per process: use unique names."""
        return cls(lambda: chromadb.EphemeralClient(settings=_chroma_settings()), name)

    @property
    def location(self) -> str:
        return str(self.path) if self.path is not None else "(in-memory)"

    def _get_client(self, *, create: bool):
        if self._client is None:
            if self.path is not None and not create and not self.path.exists():
                return None
            with self._lock:
                if self._client is None:
                    self._client = self._client_factory()
        return self._client

    def _collection(self, *, create: bool = False, metadata: dict | None = None):
        client = self._get_client(create=create)
        if client is None:
            return None
        try:
            return client.get_collection(self.name, embedding_function=None)
        except (NotFoundError, ValueError):
            if not create:
                return None
        return client.create_collection(
            self.name,
            embedding_function=None,
            configuration={"hnsw": {"space": _DISTANCE_SPACE}},
            metadata=metadata or {"schema_version": SCHEMA_VERSION},
        )

    @contextmanager
    def _guard(self, operation: str) -> Iterator[None]:
        try:
            yield
        except VectorStoreError:
            raise
        except Exception as exc:
            logger.warning("vector store %s failed: %s", operation, type(exc).__name__)
            raise VectorStoreError(f"vector_store_{operation}") from exc

    # -- read -----------------------------------------------------------------------
    def info(self) -> StoreInfo:
        with self._guard("info"):
            collection = self._collection()
            if collection is None:
                return StoreInfo(exists=False)
            metadata = collection.metadata or {}
            dimension = metadata.get("dimension")
            return StoreInfo(
                exists=True,
                count=collection.count(),
                embedding_model=metadata.get("embedding_model") or None,
                dimension=int(dimension) if dimension else None,
            )

    def query(
        self,
        embedding: Sequence[float],
        *,
        n: int,
        where: dict | None = None,
        include_embeddings: bool = False,
    ) -> list[VectorHit]:
        """Nearest vectors first. Empty list when the collection is missing or empty."""
        with self._guard("query"):
            collection = self._collection()
            if collection is None or n <= 0:
                return []
            include = ["distances", "metadatas"]
            if include_embeddings:
                include.append("embeddings")
            result = collection.query(
                query_embeddings=[list(map(float, embedding))],
                n_results=n,
                where=where or None,
                include=include,
            )
            ids = (result.get("ids") or [[]])[0]
            distances = (result.get("distances") or [[]])[0]
            metadatas = (result.get("metadatas") or [[]])[0] or [None] * len(ids)
            embeddings = None
            if include_embeddings and result.get("embeddings") is not None:
                embeddings = result["embeddings"][0]
            hits = []
            for index, raw_id in enumerate(ids):
                vector = None
                if embeddings is not None:
                    vector = np.asarray(embeddings[index], dtype=float)
                hits.append(
                    VectorHit(
                        book_id=int(raw_id),
                        distance=float(distances[index]),
                        metadata=dict(metadatas[index] or {}),
                        embedding=vector,
                    )
                )
            return hits

    def get_embeddings(self, book_ids: Iterable[int]) -> dict[int, np.ndarray]:
        ids = [str(book_id) for book_id in dict.fromkeys(book_ids)]
        if not ids:
            return {}
        with self._guard("get"):
            collection = self._collection()
            if collection is None:
                return {}
            result = collection.get(ids=ids, include=["embeddings"])
            embeddings = result.get("embeddings")
            if embeddings is None:
                return {}
            return {
                int(raw_id): np.asarray(embeddings[index], dtype=float)
                for index, raw_id in enumerate(result.get("ids") or [])
            }

    def all_metadata(self) -> dict[int, dict]:
        """``{book_id: vector metadata}`` for every stored vector (paged)."""
        out: dict[int, dict] = {}
        with self._guard("scan"):
            collection = self._collection()
            if collection is None:
                return out
            offset = 0
            while True:
                page = collection.get(include=["metadatas"], limit=_PAGE_SIZE, offset=offset)
                ids = page.get("ids") or []
                metadatas = page.get("metadatas") or [None] * len(ids)
                for index, raw_id in enumerate(ids):
                    out[int(raw_id)] = dict(metadatas[index] or {})
                if len(ids) < _PAGE_SIZE:
                    return out
                offset += _PAGE_SIZE

    # -- write (embed_books) --------------------------------------------------------
    def ensure_collection(self, *, embedding_model: str, dimension: int) -> None:
        with self._guard("create"):
            collection = self._collection(
                create=True,
                metadata={
                    "embedding_model": embedding_model,
                    "dimension": dimension,
                    "schema_version": SCHEMA_VERSION,
                },
            )
            metadata = dict(collection.metadata or {})
            if (
                metadata.get("embedding_model") != embedding_model
                or metadata.get("dimension") != dimension
            ):
                metadata.update(
                    embedding_model=embedding_model,
                    dimension=dimension,
                    schema_version=SCHEMA_VERSION,
                )
                collection.modify(metadata=metadata)

    def update_metadata(self, **values) -> None:
        with self._guard("modify"):
            collection = self._collection()
            if collection is None:
                return
            metadata = dict(collection.metadata or {})
            metadata.update(values)
            collection.modify(metadata=metadata)

    def upsert(
        self,
        book_ids: Sequence[int],
        embeddings: Sequence[Sequence[float]],
        metadatas: Sequence[dict],
    ) -> None:
        with self._guard("upsert"):
            collection = self._collection()
            if collection is None:
                raise VectorStoreError("vector_store_missing")
            collection.upsert(
                ids=[str(book_id) for book_id in book_ids],
                embeddings=[list(map(float, vector)) for vector in embeddings],
                metadatas=list(metadatas),
            )

    def delete(self, book_ids: Iterable[int]) -> int:
        ids = [str(book_id) for book_id in book_ids]
        if not ids:
            return 0
        with self._guard("delete"):
            collection = self._collection()
            if collection is None:
                return 0
            for start in range(0, len(ids), _PAGE_SIZE):
                collection.delete(ids=ids[start : start + _PAGE_SIZE])
            return len(ids)

    def drop(self) -> None:
        with self._guard("drop"):
            client = self._get_client(create=False)
            if client is None:
                return
            try:
                client.delete_collection(self.name)
            except (NotFoundError, ValueError):
                return


# ---------------------------------------------------------------------------
# singleton
# ---------------------------------------------------------------------------
_store: VectorStore | None = None
_override: VectorStore | None = None
_store_lock = threading.Lock()


def get_vector_store() -> VectorStore:
    global _store
    if _override is not None:
        return _override
    if _store is None:
        with _store_lock:
            if _store is None:
                _store = VectorStore.persistent(conf.vector_dir(), conf.collection_name())
    return _store


def reset_vector_store() -> None:
    global _store
    with _store_lock:
        _store = None


@contextmanager
def override_vector_store(store: VectorStore) -> Iterator[VectorStore]:
    global _override
    previous = _override
    _override = store
    try:
        yield store
    finally:
        _override = previous
