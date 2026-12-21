import pytest
from django.urls import reverse

from core.testing.factories import (
    BookFactory,
    CategoryFactory,
    RecommendationFeedbackFactory,
    RecommendationLogFactory,
)
from recommendations.models import RecommendationFeedback

pytestmark = pytest.mark.django_db

HISTORY_URL = reverse("recommendations-history")


def feedback_url(log_id):
    return reverse("recommendations-feedback", args=[log_id])


def make_log(user, books, **kwargs):
    category = books[0].category
    return RecommendationLogFactory(
        user=user,
        book_ids=[book.pk for book in books],
        reasons={str(book.pk): f"이유 {book.pk}" for book in books},
        params={
            "category": category.pk,
            "category_name": category.name,
            "mood": "calm",
            "difficulty": "easy",
            "extra_request": "",
        },
        **kwargs,
    )


# ---------------------------------------------------------------------------
# history
# ---------------------------------------------------------------------------
def test_history_requires_login(api_client):
    assert api_client.get(HISTORY_URL).status_code == 401


def test_history_lists_own_logs_with_items_and_feedback(auth_client, user, other_user):
    category = CategoryFactory(name="소설")
    books = BookFactory.create_batch(3, category=category)
    log = make_log(user, books)
    make_log(other_user, books)
    RecommendationFeedbackFactory(log=log, user=user, book=books[1], value=-1)
    RecommendationFeedbackFactory(log=log, user=user, book=books[0], value=1)
    books[2].delete()

    response = auth_client.get(HISTORY_URL)

    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 1
    assert set(body) == {"count", "next", "previous", "results"}
    entry = body["results"][0]
    assert entry["id"] == log.pk
    assert entry["source"] == "FALLBACK"
    assert entry["params"] == {
        "category": category.pk,
        "category_name": "소설",
        "mood": "calm",
        "difficulty": "easy",
        "extra_request": "",
    }
    assert [item["book"]["id"] for item in entry["items"]] == [books[0].pk, books[1].pk]
    assert [item["reason"] for item in entry["items"]] == [
        f"이유 {books[0].pk}",
        f"이유 {books[1].pk}",
    ]
    assert [item["feedback"] for item in entry["items"]] == [1, -1]
    assert "created_at" in entry


def test_history_fills_category_name_for_old_params(auth_client, user):
    book = BookFactory()
    RecommendationLogFactory(
        user=user,
        book_ids=[book.pk],
        params={"category": book.category_id, "mood": "calm", "difficulty": "easy"},
    )
    entry = auth_client.get(HISTORY_URL).json()["results"][0]
    assert entry["params"]["category_name"] == book.category.name


def test_history_is_newest_first_and_paginated(auth_client, user):
    book = BookFactory()
    logs = [make_log(user, [book]) for _ in range(3)]
    response = auth_client.get(HISTORY_URL, {"page_size": 2})
    body = response.json()
    assert body["count"] == 3
    assert [entry["id"] for entry in body["results"]] == [logs[2].pk, logs[1].pk]
    assert body["next"]


def test_history_query_count_is_fixed(auth_client, user, django_assert_max_num_queries):
    for _ in range(6):
        make_log(user, BookFactory.create_batch(3))
    with django_assert_max_num_queries(7):
        response = auth_client.get(HISTORY_URL)
    assert len(response.json()["results"]) == 6


# ---------------------------------------------------------------------------
# feedback
# ---------------------------------------------------------------------------
def test_feedback_requires_login(api_client, user):
    book = BookFactory()
    log = make_log(user, [book])
    response = api_client.post(feedback_url(log.pk), {"book_id": book.pk, "value": 1})
    assert response.status_code == 401


def test_feedback_upserts(auth_client, user):
    book = BookFactory()
    log = make_log(user, [book])

    first = auth_client.post(feedback_url(log.pk), {"book_id": book.pk, "value": 1})
    second = auth_client.post(feedback_url(log.pk), {"book_id": book.pk, "value": -1})
    third = auth_client.post(feedback_url(log.pk), {"book_id": book.pk, "value": -1})

    assert [first.status_code, second.status_code, third.status_code] == [204, 204, 204]
    assert first.content == b""
    feedback = RecommendationFeedback.objects.get()
    assert (feedback.log_id, feedback.book_id, feedback.user_id) == (log.pk, book.pk, user.pk)
    assert feedback.value == -1


def test_feedback_on_someone_elses_log_is_404(auth_client, other_user):
    book = BookFactory()
    log = make_log(other_user, [book])
    response = auth_client.post(feedback_url(log.pk), {"book_id": book.pk, "value": 1})
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"
    assert not RecommendationFeedback.objects.exists()


def test_feedback_on_unknown_log_is_404(auth_client, db):
    book = BookFactory()
    response = auth_client.post(feedback_url(999999), {"book_id": book.pk, "value": 1})
    assert response.status_code == 404


def test_feedback_book_must_be_in_the_log(auth_client, user):
    book, other = BookFactory.create_batch(2)
    log = make_log(user, [book])
    response = auth_client.post(feedback_url(log.pk), {"book_id": other.pk, "value": 1})
    assert response.status_code == 400
    assert "book_id" in response.json()["details"]


def test_feedback_on_deleted_book_is_404(auth_client, user):
    book = BookFactory()
    log = make_log(user, [book])
    book_id = book.pk
    book.delete()
    response = auth_client.post(feedback_url(log.pk), {"book_id": book_id, "value": 1})
    assert response.status_code == 404


@pytest.mark.parametrize("value", [0, 2, "up", None])
def test_feedback_value_must_be_plus_or_minus_one(auth_client, user, value):
    book = BookFactory()
    log = make_log(user, [book])
    response = auth_client.post(
        feedback_url(log.pk), {"book_id": book.pk, "value": value}, format="json"
    )
    assert response.status_code == 400
    assert "value" in response.json()["details"]
