"""Client-supplied ids outside the 64-bit range are 400 ``validation_error``, never 500."""

import pytest
from django.urls import reverse

from core.fields import MAX_DB_ID
from core.testing.factories import BookFactory, CategoryFactory, RecommendationLogFactory

pytestmark = pytest.mark.django_db

HUGE = 99999999999999999999  # > 2**63 - 1
TOO_BIG = MAX_DB_ID + 1


@pytest.mark.parametrize("value", [str(HUGE), str(TOO_BIG), "0", "-1"])
@pytest.mark.parametrize(
    ("url_name", "param"),
    [("threads-list", "book"), ("books-list", "category")],
)
def test_query_ids_out_of_range(api_client, url_name, param, value):
    response = api_client.get(reverse(url_name), {param: value})
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "validation_error"
    assert param in body["details"]


def test_largest_valid_id_is_just_not_found(api_client):
    response = api_client.get(reverse("threads-list"), {"book": str(MAX_DB_ID)})
    assert response.status_code == 200
    assert response.json()["count"] == 0


@pytest.mark.parametrize("value", [HUGE, TOO_BIG, str(HUGE)])
@pytest.mark.parametrize(
    ("url_name", "field", "base"),
    [
        ("reports-create", "target_id", {"target_type": "thread", "reason": "SPAM"}),
        ("threads-list", "book", {"title": "t", "content": "c"}),
        ("recommendations-create", "category", {"mood": "calm", "difficulty": "easy"}),
        ("users-me", "favorite_category_ids", {}),
    ],
)
def test_body_ids_out_of_range(auth_client, url_name, field, base, value):
    method = auth_client.patch if url_name == "users-me" else auth_client.post
    payload = {**base, field: [value] if field == "favorite_category_ids" else value}
    response = method(reverse(url_name), payload, format="json")
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "validation_error"
    assert field in body["details"]


@pytest.mark.parametrize("value", [HUGE, TOO_BIG])
def test_feedback_book_id_out_of_range(auth_client, value):
    log = RecommendationLogFactory(user=auth_client.user, book_ids=[BookFactory().pk])
    response = auth_client.post(
        reverse("recommendations-feedback", args=[log.pk]),
        {"book_id": value, "value": 1},
        format="json",
    )
    assert response.status_code == 400
    assert "book_id" in response.json()["details"]


def test_bounded_fields_still_accept_real_ids(auth_client):
    category = CategoryFactory()
    response = auth_client.patch(
        reverse("users-me"), {"favorite_category_ids": [category.pk]}, format="json"
    )
    assert response.status_code == 200
    assert [c["id"] for c in response.json()["favorite_categories"]] == [category.pk]
