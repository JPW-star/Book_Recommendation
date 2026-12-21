"""books.services shelf rules (called directly, without HTTP)."""

from datetime import date, timedelta
from unittest import mock

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from books import services
from books.models import ShelfEntry
from core.testing.factories import BookFactory, ShelfEntryFactory

pytestmark = pytest.mark.django_db

Status = ShelfEntry.Status


@pytest.fixture
def book(db):
    return BookFactory()


@pytest.fixture(autouse=True)
def hook():
    with mock.patch("books.services.on_shelf_changed") as patched:
        yield patched


def test_create_then_update(user, book, hook):
    entry, created = services.upsert_shelf_entry(user, book, status=Status.WISH)
    assert created
    assert entry.pk
    assert entry.status == Status.WISH
    again, created = services.upsert_shelf_entry(user, book, status=Status.READING, rating=2)
    assert not created
    assert again.pk == entry.pk
    assert (again.status, again.rating) == (Status.READING, 2)
    assert hook.call_count == 2


def test_new_entry_defaults(user, book):
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.READING)
    assert entry.rating is None
    assert entry.started_at is None
    assert entry.finished_at is None


def test_read_defaults_finished_at_to_kst_today(user, book):
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.READ)
    assert entry.finished_at == timezone.localdate()


def test_read_keeps_stored_finished_at(user, book):
    ShelfEntryFactory(user=user, book=book, status=Status.READ, finished_at=date(2024, 1, 1))
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.READ, rating=5)
    assert entry.finished_at == date(2024, 1, 1)


def test_wish_clears_finished_at_but_keeps_rating_and_start(user, book):
    ShelfEntryFactory(
        user=user,
        book=book,
        status=Status.READ,
        rating=3,
        started_at=date(2024, 1, 1),
        finished_at=date(2024, 2, 1),
    )
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.WISH)
    entry.refresh_from_db()
    assert entry.finished_at is None
    assert entry.rating == 3
    assert entry.started_at == date(2024, 1, 1)


def test_wish_accepts_explicit_null_finished_at(user, book):
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.WISH, finished_at=None)
    assert entry.finished_at is None


def test_wish_rejects_finished_at(user, book, hook):
    with pytest.raises(ValidationError) as exc:
        services.upsert_shelf_entry(user, book, status=Status.WISH, finished_at=date(2024, 1, 1))
    assert "finished_at" in exc.value.message_dict
    assert not ShelfEntry.objects.exists()
    hook.assert_not_called()


def test_reading_keeps_finished_at(user, book):
    ShelfEntryFactory(user=user, book=book, status=Status.READ, finished_at=date(2024, 2, 1))
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.READING)
    assert entry.finished_at == date(2024, 2, 1)


@pytest.mark.parametrize("field", ["started_at", "finished_at"])
def test_future_date_rejected(user, book, field):
    tomorrow = timezone.localdate() + timedelta(days=1)
    with pytest.raises(ValidationError) as exc:
        services.upsert_shelf_entry(user, book, status=Status.READ, **{field: tomorrow})
    assert field in exc.value.message_dict
    assert not ShelfEntry.objects.exists()


def test_start_after_finish_rejected_and_rolled_back(user, book, hook):
    ShelfEntryFactory(user=user, book=book, status=Status.READING, rating=4)
    with pytest.raises(ValidationError) as exc:
        services.upsert_shelf_entry(
            user,
            book,
            status=Status.READ,
            rating=1,
            started_at=date(2024, 5, 2),
            finished_at=date(2024, 5, 1),
        )
    assert list(exc.value.message_dict) == ["finished_at"]
    stored = ShelfEntry.objects.get(user=user, book=book)
    assert (stored.status, stored.rating) == (Status.READING, 4)
    hook.assert_not_called()


def test_reading_may_start_after_previous_finish(user, book):
    """Re-reading: READ -> READING keeps the old finished_at; a new start date is fine."""
    ShelfEntryFactory(user=user, book=book, status=Status.READ, finished_at=date(2024, 2, 1))
    today = timezone.localdate()
    entry, _ = services.upsert_shelf_entry(
        user, book, status=Status.READING, started_at=today, finished_at=date(2024, 2, 1)
    )
    assert (entry.started_at, entry.finished_at) == (today, date(2024, 2, 1))


def test_start_after_defaulted_finish_is_impossible(user, book):
    today = timezone.localdate()
    entry, _ = services.upsert_shelf_entry(user, book, status=Status.READ, started_at=today)
    assert entry.started_at == entry.finished_at == today


@pytest.mark.parametrize("rating", [0, 6, -1])
def test_rating_range(user, book, rating):
    with pytest.raises(ValidationError) as exc:
        services.upsert_shelf_entry(user, book, status=Status.READ, rating=rating)
    assert "rating" in exc.value.message_dict


def test_invalid_status(user, book):
    with pytest.raises(ValidationError) as exc:
        services.upsert_shelf_entry(user, book, status="DONE")
    assert "status" in exc.value.message_dict


def test_remove(user, other_user, book, hook):
    ShelfEntryFactory(user=user, book=book)
    ShelfEntryFactory(user=other_user, book=book)
    assert services.remove_shelf_entry(user, book) is True
    assert not ShelfEntry.objects.filter(user=user).exists()
    assert ShelfEntry.objects.filter(user=other_user).exists()
    hook.assert_called_once_with(user)


def test_remove_missing_returns_false(user, book, hook):
    assert services.remove_shelf_entry(user, book) is False
    hook.assert_not_called()


def test_hook_runs_inside_the_transaction(user, book, hook):
    hook.side_effect = RuntimeError("badge evaluation failed")
    with pytest.raises(RuntimeError):
        services.upsert_shelf_entry(user, book, status=Status.READ)
    assert not ShelfEntry.objects.exists()


# ---------------------------------------------------------------------------
# concurrent first insert
# ---------------------------------------------------------------------------
def test_racing_first_insert_becomes_an_update(user, book, monkeypatch):
    """The loser of two simultaneous first PUTs updates the winner's row instead of 409."""
    winner = ShelfEntryFactory(user=user, book=book, status=Status.WISH, rating=4)
    real_lookup = services._locked_entry
    calls = []

    def lookup_before_the_winner_committed(*args):
        calls.append(args)
        return None if len(calls) == 1 else real_lookup(*args)

    monkeypatch.setattr(services, "_locked_entry", lookup_before_the_winner_committed)

    entry, created = services.upsert_shelf_entry(user, book, status=Status.READING)

    assert created is False
    assert entry.pk == winner.pk
    assert entry.status == Status.READING
    assert entry.rating == 4  # unsent fields keep the stored value
    assert ShelfEntry.objects.filter(user=user, book=book).count() == 1
    assert len(calls) == 2


def test_racing_insert_over_the_api_is_not_409(auth_client, user, book, monkeypatch):
    ShelfEntryFactory(user=user, book=book, status=Status.WISH)
    real_lookup = services._locked_entry
    calls = []

    def stale(*args):
        calls.append(args)
        return None if len(calls) == 1 else real_lookup(*args)

    monkeypatch.setattr(services, "_locked_entry", stale)
    response = auth_client.put(f"/api/v1/books/{book.pk}/shelf/", {"status": "READ"})
    assert response.status_code == 200
    assert response.json()["status"] == "READ"
