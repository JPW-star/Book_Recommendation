"""Shelf (서재 + 별점) state changes (spec §4.4).

Rules for ``upsert_shelf_entry`` (also documented in spec §8):

* Fields left out keep their stored value (``None`` for a new entry); an explicit ``None``
  clears the field. ``status`` is always required.
* ``rating`` is 1..5 or ``None`` and is kept on every status change.
* Dates may not be later than today (Asia/Seoul).
* ``READ`` without a ``finished_at`` gets today, and a READ entry needs
  ``started_at <= finished_at`` (checked on the values that will be stored).
* ``WISH`` never has a ``finished_at``: switching to WISH clears it and sending one is a
  validation error. Switching from READ to READING keeps ``finished_at`` (re-reading), so
  a READING entry may start after its previous ``finished_at`` and is not order-checked.

Both functions run inside ``transaction.atomic`` and call
``gamification.services.on_shelf_changed(user)`` (READ_COUNT / RATING_COUNT badges).
The upsert is idempotent under concurrency: when two first inserts race, the loser's
``IntegrityError`` (``unique_shelf_entry``) is retried once as an update of the winner's row.
"""

import logging

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from gamification.services import on_shelf_changed

from .models import ShelfEntry

logger = logging.getLogger(__name__)

Status = ShelfEntry.Status

#: sentinel for "field not sent" (keeps the stored value), distinct from ``None`` (clear it)
UNSET = object()

MSG_FUTURE_DATE = "오늘 이후의 날짜는 입력할 수 없습니다."
MSG_START_AFTER_FINISH = "읽기 시작한 날은 다 읽은 날보다 늦을 수 없습니다."
MSG_WISH_FINISHED = "'읽고 싶은' 책에는 다 읽은 날을 넣을 수 없습니다."
MSG_INVALID_STATUS = "올바른 서재 상태가 아닙니다."
MSG_INVALID_RATING = "별점은 1점에서 5점 사이여야 합니다."


def _resolve(value, stored):
    return stored if value is UNSET else value


def _validate(entry: ShelfEntry, *, sent_finished: bool, sent_started: bool) -> None:
    errors: dict[str, list[str]] = {}
    if entry.status not in Status.values:
        errors["status"] = [MSG_INVALID_STATUS]
    if entry.rating is not None and not 1 <= entry.rating <= 5:
        errors["rating"] = [MSG_INVALID_RATING]

    today = timezone.localdate()
    for field in ("started_at", "finished_at"):
        value = getattr(entry, field)
        if value is not None and value > today:
            errors.setdefault(field, []).append(MSG_FUTURE_DATE)

    if (
        entry.status == Status.READ
        and entry.started_at is not None
        and entry.finished_at is not None
        and entry.started_at > entry.finished_at
        and "started_at" not in errors
        and "finished_at" not in errors
    ):
        # point at the field the client just sent (the stored one may be the other side)
        field = "started_at" if sent_started and not sent_finished else "finished_at"
        errors[field] = [MSG_START_AFTER_FINISH]

    if errors:
        raise ValidationError(errors)


def upsert_shelf_entry(
    user,
    book,
    *,
    status: str,
    rating=UNSET,
    started_at=UNSET,
    finished_at=UNSET,
) -> tuple[ShelfEntry, bool]:
    """Create or update ``user``'s shelf entry for ``book``. Returns ``(entry, created)``.

    Raises ``django.core.exceptions.ValidationError`` (field -> messages) on rule violations.
    """
    if status == Status.WISH and finished_at not in (UNSET, None):
        raise ValidationError({"finished_at": [MSG_WISH_FINISHED]})

    changes = {
        "status": status,
        "rating": rating,
        "started_at": started_at,
        "finished_at": finished_at,
    }
    try:
        entry, created = _upsert(user, book, **changes)
    except IntegrityError:
        # a concurrent request created the entry between our lookup and insert: apply this
        # request as an update of that row instead of answering 409
        if not ShelfEntry.objects.filter(user=user, book=book).exists():
            raise
        entry, created = _upsert(user, book, **changes)

    logger.debug(
        "shelf %s user=%s book=%s status=%s",
        "created" if created else "updated",
        user.pk,
        book.pk,
        entry.status,
    )
    return entry, created


def _locked_entry(user, book) -> ShelfEntry | None:
    return ShelfEntry.objects.select_for_update().filter(user=user, book=book).first()


def _upsert(user, book, *, status, rating, started_at, finished_at) -> tuple[ShelfEntry, bool]:
    with transaction.atomic():
        entry = _locked_entry(user, book)
        created = entry is None
        if created:
            entry = ShelfEntry(user=user, book=book)

        entry.status = status
        entry.rating = _resolve(rating, entry.rating)
        entry.started_at = _resolve(started_at, entry.started_at)
        entry.finished_at = _resolve(finished_at, entry.finished_at)

        if status == Status.WISH:
            entry.finished_at = None
        elif status == Status.READ and entry.finished_at is None:
            entry.finished_at = timezone.localdate()

        _validate(
            entry,
            sent_finished=finished_at is not UNSET,
            sent_started=started_at is not UNSET,
        )
        entry.save()
        on_shelf_changed(user)
    return entry, created


def remove_shelf_entry(user, book) -> bool:
    """Delete ``user``'s entry for ``book``. Returns ``False`` when it was not on the shelf."""
    with transaction.atomic():
        deleted, _ = ShelfEntry.objects.filter(user=user, book=book).delete()
        if not deleted:
            return False
        on_shelf_changed(user)
    return True
