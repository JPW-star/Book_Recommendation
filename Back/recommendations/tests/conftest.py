"""Fixtures for the recommendation tests.

Every test here runs with no API client ("no key") and its own empty in-memory Chroma
collection, so nothing can reach the network or the repo's ``vector_storage/``.
"""

import uuid
from types import SimpleNamespace

import pytest

from core.testing.factories import BookFactory, CategoryFactory
from recommendations.clients import override_clients
from recommendations.retrieval.indexing import sync_index
from recommendations.retrieval.vector_store import VectorStore, override_vector_store

from .fakes import FakeEmbedder, FakeLLM


@pytest.fixture(autouse=True)
def vector_store():
    store = VectorStore.ephemeral(f"test-{uuid.uuid4().hex[:16]}")
    with override_clients(llm=None, embedder=None), override_vector_store(store):
        yield store
    store.drop()


@pytest.fixture
def fake_llm():
    llm = FakeLLM()
    with override_clients(llm=llm):
        yield llm


@pytest.fixture
def fake_embedder():
    embedder = FakeEmbedder()
    with override_clients(embedder=embedder):
        yield embedder


@pytest.fixture
def index_books(vector_store, fake_embedder):
    """Embed every book currently in the DB with the fake embedder, then forget those calls."""

    def _index():
        report = sync_index(store=vector_store, embedder=fake_embedder, model=fake_embedder.model)
        fake_embedder.calls.clear()
        return report

    return _index


@pytest.fixture
def catalog(db):
    """Two categories with distinguishable vocabulary for the fake embedder."""
    novel = CategoryFactory(name="소설", slug="novel", order=1)
    science = CategoryFactory(name="과학", slug="science-it", order=2)
    novel_books = [
        BookFactory(
            category=novel,
            title=f"잔잔한 소설 {i}",
            description=f"잔잔한 위로 가족 일상 이야기 {i}",
        )
        for i in range(8)
    ]
    science_books = [
        BookFactory(
            category=science,
            title=f"우주 과학책 {i}",
            description=f"우주 별 물리 탐구 과학 {i}",
        )
        for i in range(5)
    ]
    return SimpleNamespace(
        novel=novel, science=science, novel_books=novel_books, science_books=science_books
    )
