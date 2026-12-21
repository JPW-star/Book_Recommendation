"""Staff moderation endpoints (spec §4.7)."""

from datetime import timedelta

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from conftest import make_auth_client
from core.testing.factories import CommentFactory, ReportFactory, ThreadFactory, UserFactory
from moderation.models import Report
from notifications.models import Notification
from threads.models import Comment, Thread

pytestmark = pytest.mark.django_db

LIST = reverse("moderation-reports")

REPORT_KEYS = {
    "id",
    "target_type",
    "target",
    "reason",
    "detail",
    "reporter",
    "status",
    "created_at",
    "resolved_by",
    "resolved_at",
    "report_count",
}
TARGET_KEYS = {"id", "excerpt", "title", "content", "user", "is_hidden", "thread_id"}


def resolve_url(report) -> str:
    return reverse("moderation-report-resolve", args=[report.pk])


def unhide_url(target_type: str, pk: int) -> str:
    return reverse(f"moderation-{target_type}-unhide", args=[pk])


def comment_report(**kwargs):
    kwargs.setdefault("comment", CommentFactory())
    return ReportFactory(thread=None, **kwargs)


def mini(user) -> dict:
    return {"id": user.pk, "username": user.username, "rank": user.rank}


# ---------------------------------------------------------------------------
# permissions
# ---------------------------------------------------------------------------
class TestPermissions:
    @pytest.fixture
    def endpoints(self):
        report = ReportFactory()
        thread = ThreadFactory(is_hidden=True)
        comment = CommentFactory(is_hidden=True)
        return [
            ("get", LIST, None),
            ("post", resolve_url(report), {"action": "dismiss"}),
            ("post", unhide_url("thread", thread.pk), None),
            ("post", unhide_url("comment", comment.pk), None),
        ]

    def test_anonymous_is_401(self, api_client, endpoints):
        for method, url, data in endpoints:
            assert getattr(api_client, method)(url, data).status_code == 401, url

    def test_non_staff_is_403(self, auth_client, endpoints):
        for method, url, data in endpoints:
            response = getattr(auth_client, method)(url, data)
            assert response.status_code == 403, url
            assert response.json()["code"] == "permission_denied"
        assert Report.objects.get().status == Report.Status.PENDING
        assert Thread.objects.filter(is_hidden=True).count() == 1
        assert Comment.objects.filter(is_hidden=True).count() == 1


# ---------------------------------------------------------------------------
# GET /moderation/reports/
# ---------------------------------------------------------------------------
class TestReportList:
    def test_thread_report_shape(self, staff_client):
        author = UserFactory()
        thread = ThreadFactory(user=author, title="문제의 글", content="본문\n\n내용")
        report = ReportFactory(thread=thread, reason=Report.Reason.ABUSE, detail="욕설")
        ReportFactory(thread=thread)  # second pending report on the same target

        response = staff_client.get(LIST)

        assert response.status_code == 200
        body = response.json()
        assert body["count"] == 2
        item = next(r for r in body["results"] if r["id"] == report.pk)
        assert set(item) == REPORT_KEYS
        assert item["target_type"] == "thread"
        assert item["target"] == {
            "id": thread.pk,
            "excerpt": "문제의 글",
            "title": "문제의 글",
            "content": "본문 내용",
            "user": mini(author),
            "is_hidden": False,
            "thread_id": thread.pk,
        }
        assert item["reason"] == "ABUSE"
        assert item["detail"] == "욕설"
        assert item["reporter"] == mini(report.reporter)
        assert item["status"] == "PENDING"
        assert item["resolved_by"] is None
        assert item["resolved_at"] is None
        assert item["report_count"] == 2

    def test_comment_report_shape(self, staff_client):
        comment = CommentFactory(content="가" * 300)
        report = comment_report(comment=comment)

        item = staff_client.get(LIST).json()["results"][0]

        assert item["id"] == report.pk
        assert item["target_type"] == "comment"
        target = item["target"]
        assert set(target) == TARGET_KEYS
        assert target["id"] == comment.pk
        assert target["title"] is None
        assert len(target["excerpt"]) == 100
        assert target["excerpt"] == target["content"]
        assert target["thread_id"] == comment.thread_id
        assert target["user"] == mini(comment.user)
        assert item["report_count"] == 1

    def test_report_count_is_per_target_and_pending_only(self, staff_client):
        thread = ThreadFactory()
        comment = CommentFactory(thread=thread)
        ReportFactory.create_batch(2, thread=thread)
        ReportFactory(thread=thread, status=Report.Status.DISMISSED)
        comment_report(comment=comment)

        results = staff_client.get(LIST).json()["results"]

        counts = {(r["target_type"], r["target"]["id"]): r["report_count"] for r in results}
        assert counts == {("thread", thread.pk): 2, ("comment", comment.pk): 1}

    def test_default_pending_newest_first_and_status_filter(self, staff_client):
        old = ReportFactory()
        new = ReportFactory()
        Report.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=1))
        dismissed = ReportFactory(status=Report.Status.DISMISSED)
        resolved = ReportFactory(status=Report.Status.RESOLVED)

        def ids(params=None):
            return [r["id"] for r in staff_client.get(LIST, params or {}).json()["results"]]

        assert ids() == [new.pk, old.pk]
        assert ids({"status": "DISMISSED"}) == [dismissed.pk]
        assert ids({"status": "resolved"}) == [resolved.pk]

    def test_invalid_status_is_400(self, staff_client):
        response = staff_client.get(LIST, {"status": "DONE"})
        assert response.status_code == 400
        assert "status" in response.json()["details"]

    def test_constant_query_count(self, staff_client, django_assert_max_num_queries):
        def make(n):
            for _ in range(n):
                ReportFactory()
                comment_report()

        def count():
            with CaptureQueriesContext(connection) as ctx:
                assert staff_client.get(LIST, {"page_size": 100}).status_code == 200
            return len(ctx.captured_queries)

        make(3)
        small = count()
        make(17)
        with django_assert_max_num_queries(3):  # staff user + count + page
            staff_client.get(LIST, {"page_size": 100})
        assert count() == small


# ---------------------------------------------------------------------------
# POST /moderation/reports/{id}/resolve/
# ---------------------------------------------------------------------------
class TestResolve:
    def test_hide_thread(self, staff_user, staff_client, api_client):
        author = UserFactory()
        thread = ThreadFactory(user=author)
        report = ReportFactory(thread=thread)
        other_pending = ReportFactory(thread=thread)
        already_dismissed = ReportFactory(thread=thread, status=Report.Status.DISMISSED)
        unrelated = ReportFactory()

        response = staff_client.post(resolve_url(report), {"action": "hide"})

        assert response.status_code == 200
        body = response.json()
        assert set(body) == REPORT_KEYS
        assert body["status"] == "RESOLVED"
        assert body["resolved_by"] == mini(staff_user)
        assert body["resolved_at"] is not None
        assert body["target"]["is_hidden"] is True
        assert body["report_count"] == 0

        thread.refresh_from_db()
        assert thread.is_hidden is True
        for pending in (report, other_pending):
            pending.refresh_from_db()
            assert pending.status == Report.Status.RESOLVED
            assert pending.resolved_by == staff_user
            assert pending.resolved_at is not None
        already_dismissed.refresh_from_db()
        assert already_dismissed.status == Report.Status.DISMISSED
        assert already_dismissed.resolved_by is None
        unrelated.refresh_from_db()
        assert unrelated.status == Report.Status.PENDING

        notification = Notification.objects.get(
            recipient=author, type=Notification.Type.CONTENT_HIDDEN
        )
        assert notification.payload == {"target_type": "thread"}
        assert notification.thread == thread
        assert notification.actor is None

        # hidden for everyone but staff
        assert api_client.get(reverse("threads-detail", args=[thread.pk])).status_code == 404
        assert make_auth_client(author).get(reverse("threads-list")).json()["count"] == 1
        assert staff_client.get(reverse("threads-detail", args=[thread.pk])).status_code == 200

    def test_hide_comment(self, staff_client, api_client):
        comment = CommentFactory()
        report = comment_report(comment=comment)
        other = comment_report(comment=comment)

        response = staff_client.post(resolve_url(report), {"action": "hide"})

        assert response.status_code == 200
        comment.refresh_from_db()
        assert comment.is_hidden is True
        other.refresh_from_db()
        assert other.status == Report.Status.RESOLVED
        notification = Notification.objects.get(
            recipient=comment.user, type=Notification.Type.CONTENT_HIDDEN
        )
        assert notification.payload == {"target_type": "comment"}
        assert notification.comment == comment
        assert notification.thread == comment.thread

        listing = api_client.get(reverse("threads-comments", args=[comment.thread_id])).json()
        assert listing["count"] == 0
        thread = api_client.get(reverse("threads-detail", args=[comment.thread_id])).json()
        assert thread["comment_count"] == 0

    def test_dismiss_only_that_report(self, staff_user, staff_client):
        thread = ThreadFactory()
        report = ReportFactory(thread=thread)
        other = ReportFactory(thread=thread)

        response = staff_client.post(resolve_url(report), {"action": "dismiss"})

        assert response.status_code == 200
        assert response.json()["status"] == "DISMISSED"
        assert response.json()["report_count"] == 1
        report.refresh_from_db()
        assert report.status == Report.Status.DISMISSED
        assert report.resolved_by == staff_user
        other.refresh_from_db()
        assert other.status == Report.Status.PENDING
        thread.refresh_from_db()
        assert thread.is_hidden is False
        assert not Notification.objects.filter(type=Notification.Type.CONTENT_HIDDEN).exists()

    @pytest.mark.parametrize("status", [Report.Status.RESOLVED, Report.Status.DISMISSED])
    def test_already_handled_is_409(self, staff_client, status):
        report = ReportFactory(status=status)
        response = staff_client.post(resolve_url(report), {"action": "hide"})
        assert response.status_code == 409
        assert response.json()["code"] == "conflict"
        report.thread.refresh_from_db()
        assert report.thread.is_hidden is False

    def test_second_resolve_on_same_target_is_409(self, staff_client):
        thread = ThreadFactory()
        first = ReportFactory(thread=thread)
        second = ReportFactory(thread=thread)
        assert staff_client.post(resolve_url(first), {"action": "hide"}).status_code == 200
        assert staff_client.post(resolve_url(second), {"action": "dismiss"}).status_code == 409

    def test_unknown_report_is_404(self, staff_client):
        url = reverse("moderation-report-resolve", args=[999999])
        assert staff_client.post(url, {"action": "hide"}).status_code == 404

    @pytest.mark.parametrize("data", [{}, {"action": "delete"}])
    def test_invalid_action_is_400(self, staff_client, data):
        report = ReportFactory()
        response = staff_client.post(resolve_url(report), data)
        assert response.status_code == 400
        assert "action" in response.json()["details"]

    def test_hide_already_hidden_target_does_not_notify_again(self, staff_client):
        thread = ThreadFactory(is_hidden=True)  # e.g. hidden from the Django admin
        report = ReportFactory(thread=thread)
        assert staff_client.post(resolve_url(report), {"action": "hide"}).status_code == 200
        assert not Notification.objects.filter(type=Notification.Type.CONTENT_HIDDEN).exists()


# ---------------------------------------------------------------------------
# POST /moderation/{thread|comment}/{id}/unhide/
# ---------------------------------------------------------------------------
class TestUnhide:
    def test_unhide_thread(self, staff_client, api_client):
        thread = ThreadFactory(is_hidden=True)

        response = staff_client.post(unhide_url("thread", thread.pk))

        assert response.status_code == 200
        assert response.json() == {"target_type": "thread", "id": thread.pk, "is_hidden": False}
        thread.refresh_from_db()
        assert thread.is_hidden is False
        assert api_client.get(reverse("threads-detail", args=[thread.pk])).status_code == 200

    def test_unhide_comment(self, staff_client):
        comment = CommentFactory(is_hidden=True)

        response = staff_client.post(unhide_url("comment", comment.pk))

        assert response.status_code == 200
        assert response.json() == {"target_type": "comment", "id": comment.pk, "is_hidden": False}
        assert Comment.objects.get(pk=comment.pk).is_hidden is False

    def test_idempotent(self, staff_client):
        thread = ThreadFactory()
        assert staff_client.post(unhide_url("thread", thread.pk)).status_code == 200

    @pytest.mark.parametrize("target_type", ["thread", "comment"])
    def test_unknown_is_404(self, staff_client, target_type):
        assert staff_client.post(unhide_url(target_type, 999999)).status_code == 404
