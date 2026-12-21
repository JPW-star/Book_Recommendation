import pytest
from django.urls import reverse

from recommendations import conf

pytestmark = pytest.mark.django_db

OPTIONS_URL = reverse("recommendations-options")
HEALTH_URL = reverse("recommendations-health")


def test_options_are_public(api_client, catalog):
    response = api_client.get(OPTIONS_URL)

    assert response.status_code == 200
    body = response.json()
    assert [c["slug"] for c in body["categories"]] == ["novel", "science-it"]
    assert body["categories"][0] == {
        "id": catalog.novel.pk,
        "name": "소설",
        "slug": "novel",
        "book_count": len(catalog.novel_books),
    }
    assert body["moods"][0] == {"value": "calm", "label": "잔잔한"}
    assert len(body["moods"]) == len(conf.MOODS)
    assert body["difficulties"] == [
        {"value": option.value, "label": option.label} for option in conf.DIFFICULTIES
    ]
    assert all(option["value"].isascii() for option in body["moods"] + body["difficulties"])


def test_health_is_staff_only(api_client, auth_client):
    assert api_client.get(HEALTH_URL).status_code == 401
    assert auth_client.get(HEALTH_URL).status_code == 403


def test_health_without_vectors(staff_client, catalog, settings):
    body = staff_client.get(HEALTH_URL).json()
    assert body["vector_count"] == 0
    assert body["book_count"] == 13
    assert body["embedding_model"] is None
    assert body["api_configured"] is False
    assert body["configured_embedding_model"] == settings.AI_EMBEDDING_MODEL
    assert body["model_mismatch"] is False


def test_health_with_vectors(staff_client, catalog, index_books, fake_embedder):
    index_books()
    body = staff_client.get(HEALTH_URL).json()
    assert body["vector_count"] == 13
    assert body["embedding_model"] == fake_embedder.model
    assert body["model_mismatch"] is True  # fake model != settings.AI_EMBEDDING_MODEL
