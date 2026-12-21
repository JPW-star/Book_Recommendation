import pytest
from django.db import IntegrityError, transaction

from core.testing.factories import RecommendationFeedbackFactory, RecommendationLogFactory

pytestmark = pytest.mark.django_db


def test_log_defaults():
    log = RecommendationLogFactory()
    assert log.book_ids == []
    assert log.reasons == {}
    assert str(log).startswith(f"#{log.pk}")


def test_feedback_unique_per_log_book_user():
    feedback = RecommendationFeedbackFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        RecommendationFeedbackFactory(log=feedback.log, book=feedback.book)


def test_feedback_value_must_be_plus_or_minus_one():
    with pytest.raises(IntegrityError), transaction.atomic():
        RecommendationFeedbackFactory(value=0)
