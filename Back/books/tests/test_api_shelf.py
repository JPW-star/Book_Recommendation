"""PUT/DELETE /books/{id}/shelf/, GET /shelf/, GET /users/{username}/shelf/ (spec §4.4)."""

from datetime import date, timedelta
from unittest import mock

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from books.models import ShelfEntry
from conftest import make_auth_client
from core.testing.factories import BookFactory, ShelfEntryFactory, UserFactory
from gamification.models import UserBadge

pytestmark = pytest.mark.django_db

Status = ShelfEntry.Status
MY_SHELF_URL = reverse("shelf-list")
SHELF_OUT_FIELDS = {"id", "status", "rating", "started_at", "finished_at", "updated_at"}


def shelf_url(book_id):
    return reverse("books-shelf", args=[book_id])


def user_shelf_url(username):
    return reverse("users-shelf", args=[username])


def ids(results):
    return [row["id"] for row in results]


@pytest.fixture
def book(db):
    return BookFactory()


@pytest.fixture
def today():
    return timezone.localdate()


# ---------------------------------------------------------------------------
# PUT /books/{id}/shelf/
# ---------------------------------------------------------------------------
class TestShelfPut:
    def test_requires_login(self, api_client, book):
        response = api_client.put(shelf_url(book.id), {"status": "WISH"})
        assert response.status_code == 401
        assert response.data["code"] == "not_authenticated"
        assert not ShelfEntry.objects.exists()

    def test_create_returns_201_shelf_out(self, auth_client, user, book):
        response = auth_client.put(shelf_url(book.id), {"status": "WISH"})
        assert response.status_code == 201
        assert set(response.data) == SHELF_OUT_FIELDS
        entry = ShelfEntry.objects.get(user=user, book=book)
        assert response.data["id"] == entry.id
        assert response.data["status"] == "WISH"
        assert response.data["rating"] is None
        assert response.data["finished_at"] is None

    def test_update_returns_200_and_keeps_one_row(self, auth_client, user, book):
        auth_client.put(shelf_url(book.id), {"status": "WISH"})
        response = auth_client.put(shelf_url(book.id), {"status": "READING", "rating": 4})
        assert response.status_code == 200
        assert response.data["status"] == "READING"
        assert response.data["rating"] == 4
        assert ShelfEntry.objects.filter(user=user, book=book).count() == 1

    def test_read_without_finished_at_gets_today(self, auth_client, book, today):
        response = auth_client.put(shelf_url(book.id), {"status": "READ", "rating": 5})
        assert response.data["finished_at"] == today.isoformat()

    def test_read_with_explicit_null_finished_at_gets_today(self, auth_client, book, today):
        response = auth_client.put(shelf_url(book.id), {"status": "READ", "finished_at": None})
        assert response.data["finished_at"] == today.isoformat()

    def test_read_keeps_given_dates(self, auth_client, book):
        body = {"status": "READ", "started_at": "2025-01-02", "finished_at": "2025-02-03"}
        response = auth_client.put(shelf_url(book.id), body)
        assert response.data["started_at"] == "2025-01-02"
        assert response.data["finished_at"] == "2025-02-03"

    def test_omitted_fields_keep_stored_values_and_null_clears(self, auth_client, user, book):
        auth_client.put(
            shelf_url(book.id),
            {"status": "READING", "rating": 3, "started_at": "2025-01-01"},
        )
        kept = auth_client.put(shelf_url(book.id), {"status": "READING"}).data
        assert kept["rating"] == 3
        assert kept["started_at"] == "2025-01-01"
        cleared = auth_client.put(shelf_url(book.id), {"status": "READING", "rating": None})
        assert cleared.data["rating"] is None
        assert cleared.data["started_at"] == "2025-01-01"

    def test_switching_read_to_wish_clears_finished_at_keeps_rating(self, auth_client, book):
        auth_client.put(
            shelf_url(book.id),
            {"status": "READ", "rating": 4, "finished_at": "2025-05-05"},
        )
        response = auth_client.put(shelf_url(book.id), {"status": "WISH"})
        assert response.data["status"] == "WISH"
        assert response.data["finished_at"] is None
        assert response.data["rating"] == 4

    def test_switching_read_to_reading_keeps_finished_at(self, auth_client, book):
        auth_client.put(shelf_url(book.id), {"status": "READ", "finished_at": "2025-05-05"})
        response = auth_client.put(shelf_url(book.id), {"status": "READING"})
        assert response.data["status"] == "READING"
        assert response.data["finished_at"] == "2025-05-05"

    def test_frontend_full_body_flow(self, auth_client, book, today):
        """The client always sends every field, with explicit nulls (see spec §8)."""
        url = shelf_url(book.id)
        iso = today.isoformat()
        wish = {"status": "WISH", "rating": None, "started_at": None, "finished_at": None}
        assert auth_client.put(url, wish).status_code == 201

        reading = {"status": "READING", "rating": None, "started_at": iso, "finished_at": None}
        assert auth_client.put(url, reading).data["started_at"] == iso

        read = {"status": "READ", "rating": 4, "started_at": iso, "finished_at": iso}
        data = auth_client.put(url, read).data
        assert (data["status"], data["rating"], data["finished_at"]) == ("READ", 4, iso)

        # back to WISH: the client clears both dates, the rating survives unless nulled
        back = {"status": "WISH", "rating": 4, "started_at": None, "finished_at": None}
        data = auth_client.put(url, back).data
        assert (data["started_at"], data["finished_at"], data["rating"]) == (None, None, 4)

    def test_rereading_with_stale_finished_at_is_accepted(self, auth_client, user, book, today):
        ShelfEntryFactory(user=user, book=book, status=Status.READ, finished_at=date(2025, 1, 1))
        body = {
            "status": "READING",
            "rating": None,
            "started_at": today.isoformat(),
            "finished_at": "2025-01-01",
        }
        response = auth_client.put(shelf_url(book.id), body)
        assert response.status_code == 200
        assert response.data["finished_at"] == "2025-01-01"

    def test_unknown_book_is_404(self, auth_client):
        response = auth_client.put(shelf_url(999999), {"status": "WISH"})
        assert response.status_code == 404
        assert response.data["code"] == "not_found"

    @pytest.mark.parametrize(
        ("body", "field"),
        [
            ({}, "status"),
            ({"status": "DONE"}, "status"),
            ({"status": "wish"}, "status"),
            ({"status": "READ", "rating": 0}, "rating"),
            ({"status": "READ", "rating": 6}, "rating"),
            ({"status": "READ", "rating": 4.5}, "rating"),
            ({"status": "READ", "rating": "많이"}, "rating"),
            ({"status": "READ", "finished_at": "2025-13-01"}, "finished_at"),
            ({"status": "READ", "started_at": "어제"}, "started_at"),
        ],
    )
    def test_field_validation(self, auth_client, book, body, field):
        response = auth_client.put(shelf_url(book.id), body)
        assert response.status_code == 400
        assert response.data["code"] == "validation_error"
        assert field in response.data["details"]
        assert not ShelfEntry.objects.exists()

    @pytest.mark.parametrize("field", ["started_at", "finished_at"])
    def test_future_dates_rejected(self, auth_client, book, today, field):
        tomorrow = (today + timedelta(days=1)).isoformat()
        response = auth_client.put(shelf_url(book.id), {"status": "READ", field: tomorrow})
        assert response.status_code == 400
        assert field in response.data["details"]
        assert not ShelfEntry.objects.exists()

    def test_today_is_allowed(self, auth_client, book, today):
        body = {"status": "READ", "started_at": today.isoformat(), "finished_at": today.isoformat()}
        assert auth_client.put(shelf_url(book.id), body).status_code == 201

    def test_started_after_finished_rejected(self, auth_client, book):
        body = {"status": "READ", "started_at": "2025-03-02", "finished_at": "2025-03-01"}
        response = auth_client.put(shelf_url(book.id), body)
        assert response.status_code == 400
        assert "finished_at" in response.data["details"]

    def test_started_after_stored_finished_rejected(self, auth_client, user, book):
        ShelfEntryFactory(user=user, book=book, status=Status.READ, finished_at=date(2025, 3, 1))
        response = auth_client.put(
            shelf_url(book.id), {"status": "READ", "started_at": "2025-04-01"}
        )
        assert response.status_code == 400
        assert "started_at" in response.data["details"]
        assert ShelfEntry.objects.get(user=user, book=book).started_at is None

    def test_wish_with_finished_at_rejected(self, auth_client, book):
        response = auth_client.put(
            shelf_url(book.id), {"status": "WISH", "finished_at": "2025-01-01"}
        )
        assert response.status_code == 400
        assert "finished_at" in response.data["details"]

    def test_calls_on_shelf_changed(self, auth_client, user, book):
        with mock.patch("books.services.on_shelf_changed") as hook:
            auth_client.put(shelf_url(book.id), {"status": "WISH"})
        hook.assert_called_once()
        assert hook.call_args.args[0].pk == user.pk

    def test_validation_error_does_not_call_hook(self, auth_client, book):
        with mock.patch("books.services.on_shelf_changed") as hook:
            auth_client.put(shelf_url(book.id), {"status": "WISH", "finished_at": "2025-01-01"})
        hook.assert_not_called()

    def test_five_ratings_award_reviewer_badge(self, auth_client, user):
        for book in BookFactory.create_batch(5):
            auth_client.put(shelf_url(book.id), {"status": "READ", "rating": 4})
        assert UserBadge.objects.filter(user=user, badge__code="REVIEWER_5").exists()


# ---------------------------------------------------------------------------
# DELETE /books/{id}/shelf/
# ---------------------------------------------------------------------------
class TestShelfDelete:
    def test_delete_returns_204(self, auth_client, user, book, other_user):
        ShelfEntryFactory(user=user, book=book)
        ShelfEntryFactory(user=other_user, book=book)
        with mock.patch("books.services.on_shelf_changed") as hook:
            response = auth_client.delete(shelf_url(book.id))
        assert response.status_code == 204
        assert not response.content
        assert not ShelfEntry.objects.filter(user=user).exists()
        assert ShelfEntry.objects.filter(user=other_user).exists()
        hook.assert_called_once()

    def test_not_on_shelf_is_404(self, auth_client, book, other_user):
        ShelfEntryFactory(user=other_user, book=book)
        response = auth_client.delete(shelf_url(book.id))
        assert response.status_code == 404
        assert response.data["code"] == "not_found"
        assert ShelfEntry.objects.count() == 1

    def test_unknown_book_is_404(self, auth_client):
        assert auth_client.delete(shelf_url(999999)).status_code == 404

    def test_requires_login(self, api_client, book):
        ShelfEntryFactory(book=book)
        assert api_client.delete(shelf_url(book.id)).status_code == 401
        assert ShelfEntry.objects.count() == 1


# ---------------------------------------------------------------------------
# GET /shelf/ and /users/{username}/shelf/
# ---------------------------------------------------------------------------
def make_shelf(user):
    """Three entries with distinct updated_at (oldest first) for ``user``."""
    entries = [
        ShelfEntryFactory(user=user, status=Status.WISH),
        ShelfEntryFactory(user=user, status=Status.READ, rating=5),
        ShelfEntryFactory(user=user, status=Status.READING),
    ]
    base = timezone.now() - timedelta(days=3)
    for offset, entry in enumerate(entries):
        ShelfEntry.objects.filter(pk=entry.pk).update(updated_at=base + timedelta(hours=offset))
    return entries


class TestMyShelf:
    def test_requires_login(self, api_client):
        response = api_client.get(MY_SHELF_URL)
        assert response.status_code == 401

    def test_lists_my_entries_newest_first(self, auth_client, user, other_user):
        wish, read, reading = make_shelf(user)
        ShelfEntryFactory(user=other_user)
        response = auth_client.get(MY_SHELF_URL)
        assert response.status_code == 200
        assert response.data["count"] == 3
        assert ids(response.data["results"]) == [reading.id, read.id, wish.id]
        row = response.data["results"][1]
        assert set(row) == SHELF_OUT_FIELDS | {"book"}
        assert row["book"]["id"] == read.book_id
        assert row["book"]["rating_avg"] == 5.0
        assert row["book"]["rating_count"] == 1
        assert set(row["book"]["category"]) == {"id", "name"}

    def test_update_moves_entry_to_top(self, auth_client, user):
        wish, _read, reading = make_shelf(user)
        auth_client.put(shelf_url(wish.book_id), {"status": "READING"})
        assert ids(auth_client.get(MY_SHELF_URL).data["results"])[:2] == [wish.id, reading.id]

    @pytest.mark.parametrize(("status", "index"), [("WISH", 0), ("READ", 1), ("READING", 2)])
    def test_status_filter(self, auth_client, user, status, index):
        entries = make_shelf(user)
        response = auth_client.get(MY_SHELF_URL, {"status": status})
        assert ids(response.data["results"]) == [entries[index].id]

    def test_blank_status_means_all(self, auth_client, user):
        make_shelf(user)
        assert auth_client.get(MY_SHELF_URL, {"status": ""}).data["count"] == 3

    def test_invalid_status_is_400(self, auth_client):
        response = auth_client.get(MY_SHELF_URL, {"status": "DONE"})
        assert response.status_code == 400
        assert response.data["code"] == "validation_error"
        assert "status" in response.data["details"]

    def test_constant_query_count(self, user, django_assert_max_num_queries):
        client = make_auth_client(user)
        for _ in range(3):
            ShelfEntryFactory(user=user, rating=3)
        with CaptureQueriesContext(connection) as small:
            client.get(MY_SHELF_URL)
        for _ in range(22):
            ShelfEntryFactory(user=user, rating=4)
        # auth user + COUNT + entries + books(with stats)
        with django_assert_max_num_queries(4):
            response = client.get(MY_SHELF_URL)
        assert len(response.data["results"]) == 20
        with CaptureQueriesContext(connection) as large:
            client.get(MY_SHELF_URL)
        assert len(large.captured_queries) == len(small.captured_queries)


class TestUserShelf:
    def test_public_and_paginated(self, api_client, user, other_user):
        wish, read, reading = make_shelf(user)
        ShelfEntryFactory(user=other_user)
        response = api_client.get(user_shelf_url(user.username))
        assert response.status_code == 200
        assert response.data["count"] == 3
        assert ids(response.data["results"]) == [reading.id, read.id, wish.id]

    def test_username_is_case_insensitive(self, api_client):
        owner = UserFactory(username="BookLover")
        ShelfEntryFactory(user=owner)
        response = api_client.get(user_shelf_url("booklover"))
        assert response.status_code == 200
        assert response.data["count"] == 1

    def test_status_filter_and_validation(self, api_client, user):
        entries = make_shelf(user)
        response = api_client.get(user_shelf_url(user.username), {"status": "READ"})
        assert ids(response.data["results"]) == [entries[1].id]
        bad = api_client.get(user_shelf_url(user.username), {"status": "nope"})
        assert bad.status_code == 400

    def test_unknown_user_is_404(self, api_client):
        response = api_client.get(user_shelf_url("nobody"))
        assert response.status_code == 404
        assert response.data["code"] == "not_found"

    def test_inactive_user_is_404(self, api_client):
        ghost = UserFactory(is_active=False)
        ShelfEntryFactory(user=ghost)
        assert api_client.get(user_shelf_url(ghost.username)).status_code == 404

    def test_constant_query_count(self, api_client, user, django_assert_max_num_queries):
        for _ in range(3):
            ShelfEntryFactory(user=user, rating=2)
        with CaptureQueriesContext(connection) as small:
            api_client.get(user_shelf_url(user.username))
        for _ in range(22):
            ShelfEntryFactory(user=user)
        # owner lookup + COUNT + entries + books(with stats)
        with django_assert_max_num_queries(4):
            api_client.get(user_shelf_url(user.username))
        with CaptureQueriesContext(connection) as large:
            api_client.get(user_shelf_url(user.username))
        assert len(large.captured_queries) == len(small.captured_queries)
