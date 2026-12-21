import pytest
from django.urls import reverse

from core.testing.factories import BookFactory, ShelfEntryFactory
from recommendations.retrieval.vector_store import VectorStore

pytestmark = pytest.mark.django_db


def url(book_id):
    return reverse("books-similar", args=[book_id])


def ids(response):
    return [book["id"] for book in response.json()]


@pytest.fixture
def query_spy(monkeypatch):
    calls = []
    original = VectorStore.query

    def spy(self, *args, **kwargs):
        calls.append(kwargs.get("n"))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(VectorStore, "query", spy)
    return calls


def test_unknown_book_is_404(api_client, db):
    response = api_client.get(url(999999))
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"


def test_nearest_vectors_without_itself_or_editions(api_client, catalog, index_books, fake_llm):
    book = catalog.science_books[0]
    edition = BookFactory(
        category=catalog.science, title=f"{book.title} (개정판)", description=book.description
    )
    index_books()

    response = api_client.get(url(book.pk))

    assert response.status_code == 200
    result = ids(response)
    assert book.pk not in result
    assert edition.pk not in result
    assert len(result) == 8
    others = {other.pk for other in catalog.science_books[1:]}
    assert set(result[: len(others)]) == others
    assert set(response.json()[0]) >= {"id", "title", "category", "rating_avg", "rating_count"}
    assert "max-age=300" in response["Cache-Control"]
    assert "public" in response["Cache-Control"]
    assert fake_llm.calls == []


def test_without_vectors_uses_same_category_popular(api_client, catalog):
    book = catalog.science_books[0]
    popular = catalog.science_books[3]
    ShelfEntryFactory(book=popular)
    response = api_client.get(url(book.pk))

    result = ids(response)
    assert result[0] == popular.pk
    assert book.pk not in result
    assert set(result) == {other.pk for other in catalog.science_books[1:]}


def test_book_without_vector_falls_back(api_client, catalog, index_books):
    index_books()
    newcomer = BookFactory(category=catalog.novel, title="새로 들어온 책")
    result = ids(api_client.get(url(newcomer.pk)))
    assert newcomer.pk not in result
    assert set(result) <= {book.pk for book in catalog.novel_books}
    assert len(result) == 8


def test_result_is_cached(api_client, catalog, index_books, query_spy):
    index_books()
    book = catalog.novel_books[0]
    first = ids(api_client.get(url(book.pk)))
    second = ids(api_client.get(url(book.pk)))
    assert first == second
    assert len(query_spy) == 1
