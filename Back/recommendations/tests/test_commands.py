from io import StringIO

import pytest
from django.core.management import CommandError, call_command

from core.testing.factories import BookFactory, CategoryFactory
from recommendations.clients import override_clients
from recommendations.errors import AIServiceError
from recommendations.retrieval.indexing import book_document, content_hash

from .fakes import FakeEmbedder

pytestmark = pytest.mark.django_db


@pytest.fixture
def books(db):
    category = CategoryFactory(name="소설")
    return [BookFactory(category=category, title=f"책 {i}") for i in range(5)]


def embed(*args, embedder=None, **kwargs) -> str:
    out = StringIO()
    if embedder is None:
        call_command("embed_books", *args, stdout=out, **kwargs)
    else:
        with override_clients(embedder=embedder):
            call_command("embed_books", *args, stdout=out, **kwargs)
    return out.getvalue()


def health(*args) -> str:
    out = StringIO()
    call_command("vector_health", *args, stdout=out)
    return out.getvalue()


def test_embed_books_requires_an_api_key(books, vector_store):
    with pytest.raises(CommandError, match="OPENAI_API_KEY"):
        embed()
    assert not vector_store.info().exists


def test_builds_the_index_in_id_order(books, vector_store):
    embedder = FakeEmbedder()
    output = embed("--batch-size", "2", embedder=embedder)

    info = vector_store.info()
    assert info.count == 5
    assert info.embedding_model == embedder.model
    assert info.dimension == embedder.dim
    assert [len(call) for call in embedder.calls] == [2, 2, 1]
    flat = [text for call in embedder.calls for text in call]
    assert flat == [book_document(book) for book in books]
    metadata = vector_store.all_metadata()[books[0].pk]
    assert metadata["content_hash"] == content_hash(book_document(books[0]))
    assert metadata["category_id"] == books[0].category_id
    assert "도서 5권: 임베딩 5" in output


def test_second_run_is_incremental(books, vector_store):
    embed(embedder=FakeEmbedder())
    unchanged = FakeEmbedder()
    output = embed(embedder=unchanged)
    assert unchanged.calls == []
    assert "변경 없음 5" in output

    books[2].description = "완전히 새로운 소개"
    books[2].save()
    changed = FakeEmbedder()
    embed(embedder=changed)
    assert changed.calls == [[book_document(books[2])]]


def test_vectors_of_deleted_books_are_pruned(books, vector_store):
    embed(embedder=FakeEmbedder())
    removed = books[1].pk
    books[1].delete()
    output = embed(embedder=FakeEmbedder())
    assert removed not in vector_store.all_metadata()
    assert vector_store.info().count == 4
    assert "정리 1" in output


def test_refuses_to_mix_models_without_rebuild(books, vector_store):
    embed(embedder=FakeEmbedder(model="model-a"))
    other = FakeEmbedder(model="model-b", dim=32)
    with pytest.raises(CommandError, match="--rebuild"):
        embed(embedder=other)
    assert other.calls == []

    embed("--rebuild", embedder=other)
    info = vector_store.info()
    assert (info.embedding_model, info.dimension, info.count) == ("model-b", 32, 5)


def test_failed_batches_are_reported_and_retried_next_run(books, vector_store):
    flaky = FakeEmbedder(fail_on_calls={2})
    with pytest.raises(CommandError, match="1개 배치"):
        embed("--batch-size", "2", embedder=flaky)
    assert vector_store.info().count == 3

    retry = FakeEmbedder()
    embed(embedder=retry)
    assert retry.calls == [[book_document(books[2]), book_document(books[3])]]
    assert vector_store.info().count == 5


def test_auth_error_aborts_without_leaking_details(books, vector_store):
    error = AIServiceError("embedding_error", status_code=401)
    error.__cause__ = RuntimeError("Incorrect API key provided: sk-test-SECRET")
    embedder = FakeEmbedder(error=error)
    out = StringIO()
    with override_clients(embedder=embedder), pytest.raises(CommandError) as excinfo:
        call_command("embed_books", "--batch-size", "2", stdout=out)
    assert len(embedder.calls) == 1
    assert "sk-test" not in out.getvalue()
    assert "sk-test" not in str(excinfo.value)
    assert "HTTP 401" in out.getvalue()


def test_dry_run_makes_no_calls_and_writes_nothing(books, vector_store):
    output = embed("--dry-run")
    assert "임베딩 예정 5" in output
    assert not vector_store.info().exists


def test_invalid_batch_size(books):
    with pytest.raises(CommandError, match="batch-size"):
        embed("--batch-size", "0", embedder=FakeEmbedder())


def test_vector_health_reports_missing_stale_and_orphans(books, vector_store, settings):
    embedder = FakeEmbedder(model=settings.AI_EMBEDDING_MODEL)
    embed(embedder=embedder)
    assert "정상" in health("--strict")

    books[0].title = "바뀐 제목"
    books[0].save()
    books[1].delete()
    added = BookFactory(category=books[2].category)

    output = health()
    assert "vectors: 5 / books: 5" in output
    assert f"missing (벡터 없는 도서): 1 (예: {added.pk})" in output
    assert f"stale (내용이 바뀐 도서): 1 (예: {books[0].pk})" in output
    assert "orphan (삭제된 도서의 벡터): 1" in output
    with pytest.raises(CommandError):
        health("--strict")


def test_vector_health_without_collection(books):
    output = health()
    assert "컬렉션이 없습니다" in output
    assert "missing (벡터 없는 도서): 5" in output
