import pytest
from django.db import IntegrityError, transaction

from core.testing.factories import (
    AttendanceFactory,
    BadgeFactory,
    ReputationEventFactory,
    UserBadgeFactory,
)

pytestmark = pytest.mark.django_db


def test_one_attendance_per_day():
    attendance = AttendanceFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        AttendanceFactory(user=attendance.user, date=attendance.date)


def test_user_badge_unique():
    owned = UserBadgeFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        UserBadgeFactory(user=owned.user, badge=owned.badge)


def test_reputation_event_unique_per_object():
    event = ReputationEventFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        ReputationEventFactory(user=event.user, kind=event.kind, object_id=event.object_id)


def test_str_methods():
    assert "TEST_BADGE" in str(BadgeFactory())
    assert "+10" in str(ReputationEventFactory(points=10))
    assert "@" in str(AttendanceFactory())
