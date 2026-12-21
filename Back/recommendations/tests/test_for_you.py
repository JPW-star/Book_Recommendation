import pytest
from django.urls import reverse

from books.models import Book, ShelfEntry
from core.testing.factories import (
    BookFactory,
    RecommendationFeedbackFactory,
    RecommendationLogFactory,
    ShelfEntryFactory,
    ThreadFactory,
)
from recommendations.retrieval.vector_store import VectorStore

pytestmark = pytest.mark.django_db

URL = reverse("recommendations-for-you")


def ids(response):
    return [item["book"]["id"] for item in response.json()]


@pytest.fixture
def query_spy(monkeypatch):
    calls = []
    original = VectorStore.query

    def spy(self, *args, **kwargs):
        calls.append(kwargs.get("n"))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(VectorStore, "query", spy)
    return calls


def test_requires_login(api_client):
    assert api_client.get(URL).status_code == 401


def test_new_reader_gets_overall_popular_books(auth_client, catalog, fake_llm, fake_embedder):
    BookFactory.create_batch(3, category=catalog.novel)  # 16 books in total
    response = auth_client.get(URL)

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)  # plain array, not paginated
    assert len(body) == 12
    assert {item["reason"] for item in body} == {"지금 많은 독자가 찾는 책이에요."}
    assert set(body[0]) == {"book", "reason"}
    assert fake_llm.calls == []
    assert fake_embedder.calls == []


def test_cold_start_uses_favorite_categories(auth_client, user, catalog):
    user.favorite_categories.add(catalog.science)
    body = auth_client.get(URL).json()
    science = [item for item in body if item["book"]["category"]["id"] == catalog.science.pk]
    assert body[: len(catalog.science_books)] == science
    assert len(science) == len(catalog.science_books)
    assert science[0]["reason"] == "관심 장르로 고르신 과학 분야에서 사랑받는 책이에요."


def test_taste_vector_picks_nearest_books(auth_client, user, catalog, index_books, fake_llm):
    loved = catalog.science_books[0]
    ShelfEntryFactory(user=user, book=loved, status=ShelfEntry.Status.READ, rating=5)
    index_books()

    response = auth_client.get(URL)

    body = response.json()
    result = ids(response)
    assert loved.pk not in result
    other_science = {book.pk for book in catalog.science_books[1:]}
    assert set(result[: len(other_science)]) == other_science
    assert body[0]["reason"] == (
        f"별점 5점을 주신 『{loved.title}』 같은 책을 좋아하신다면 마음에 드실 거예요."
    )
    assert len(result) == len(set(result)) <= 12
    assert fake_llm.calls == []


def test_reason_names_the_closest_seed(auth_client, user, catalog, index_books):
    ShelfEntryFactory(user=user, book=catalog.science_books[0], status=ShelfEntry.Status.READING)
    ThreadFactory(user=user, book=catalog.novel_books[0])
    index_books()

    body = auth_client.get(URL).json()
    by_category = {}
    for item in body:
        by_category.setdefault(item["book"]["category"]["id"], item["reason"])
    assert catalog.science_books[0].title in by_category[catalog.science.pk]
    assert catalog.novel_books[0].title in by_category[catalog.novel.pk]


def test_low_rated_and_disliked_books_are_not_taste_signals(auth_client, user, catalog):
    hated = catalog.science_books[0]
    ShelfEntryFactory(user=user, book=hated, status=ShelfEntry.Status.READ, rating=1)
    disliked = catalog.novel_books[0]
    log = RecommendationLogFactory(user=user, book_ids=[disliked.pk])
    RecommendationFeedbackFactory(log=log, user=user, book=disliked, value=-1)

    result = ids(auth_client.get(URL))
    assert hated.pk not in result
    assert disliked.pk not in result


def test_without_vectors_uses_the_readers_categories(auth_client, user, catalog, query_spy):
    ShelfEntryFactory(user=user, book=catalog.science_books[0], status=ShelfEntry.Status.READ)
    body = auth_client.get(URL).json()

    science = catalog.science_books[1:]
    assert [item["book"]["id"] for item in body[: len(science)]] == [
        item["book"]["id"] for item in body if item["book"]["category"]["id"] == catalog.science.pk
    ]
    assert body[0]["reason"] == "자주 담으신 과학 분야의 인기 도서예요."
    assert catalog.science_books[0].pk not in [item["book"]["id"] for item in body]
    assert query_spy == []  # empty store: no vector query at all


def test_result_is_cached_until_the_shelf_changes(
    auth_client, user, catalog, index_books, query_spy
):
    ShelfEntryFactory(user=user, book=catalog.science_books[0], status=ShelfEntry.Status.READ)
    index_books()

    first = ids(auth_client.get(URL))
    second = ids(auth_client.get(URL))
    assert first == second
    assert len(query_spy) == 1

    ShelfEntryFactory(user=user, book=Book.objects.get(pk=first[0]), status=ShelfEntry.Status.WISH)
    third = ids(auth_client.get(URL))
    assert len(query_spy) == 2
    assert first[0] not in third
