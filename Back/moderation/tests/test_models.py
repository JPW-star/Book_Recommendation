import pytest
from django.db import IntegrityError, transaction

from core.testing.factories import CommentFactory, ReportFactory, ThreadFactory
from moderation.models import Report

pytestmark = pytest.mark.django_db


def test_thread_report_defaults():
    report = ReportFactory()
    assert report.status == Report.Status.PENDING
    assert report.target_type == "thread"
    assert "thread" in str(report)


def test_comment_report():
    report = ReportFactory(thread=None, comment=CommentFactory())
    assert report.target_type == "comment"


@pytest.mark.parametrize("targets", ["none", "both"])
def test_exactly_one_target(targets):
    kwargs = (
        {"thread": None, "comment": None}
        if targets == "none"
        else {"thread": ThreadFactory(), "comment": CommentFactory()}
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        ReportFactory(**kwargs)


def test_one_report_per_reporter_and_thread():
    report = ReportFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        ReportFactory(reporter=report.reporter, thread=report.thread)


def test_one_report_per_reporter_and_comment():
    comment = CommentFactory()
    report = ReportFactory(thread=None, comment=comment)
    with pytest.raises(IntegrityError), transaction.atomic():
        ReportFactory(reporter=report.reporter, thread=None, comment=comment)


def test_different_reporters_may_report_same_target():
    thread = ThreadFactory()
    ReportFactory(thread=thread)
    ReportFactory(thread=thread)
    assert Report.objects.filter(thread=thread).count() == 2
