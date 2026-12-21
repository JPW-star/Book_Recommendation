"""POST /reports/ (spec §4.7)."""

import pytest
from django.urls import reverse

from core.testing.factories import CommentFactory, ReportFactory, ThreadFactory
from moderation.models import Report

pytestmark = pytest.mark.django_db

URL = reverse("reports-create")


def payload(target_type="thread", target_id=None, **overrides):
    return {"target_type": target_type, "target_id": target_id, "reason": "SPAM", **overrides}


class TestCreateReport:
    def test_report_thread(self, user, auth_client):
        thread = ThreadFactory()

        response = auth_client.post(URL, payload(target_id=thread.pk, detail="광고입니다"))

        assert response.status_code == 201
        body = response.json()
        assert set(body) == {"id", "target_type", "target_id", "reason", "detail", "created_at"}
        assert body["target_type"] == "thread"
        assert body["target_id"] == thread.pk
        report = Report.objects.get(pk=body["id"])
        assert report.reporter == user
        assert report.thread == thread
        assert report.comment is None
        assert report.status == Report.Status.PENDING
        assert report.detail == "광고입니다"

    def test_report_comment(self, auth_client):
        comment = CommentFactory()

        response = auth_client.post(URL, payload("comment", comment.pk, reason="ABUSE"))

        assert response.status_code == 201
        assert response.json()["target_type"] == "comment"
        report = Report.objects.get()
        assert report.comment == comment
        assert report.thread is None
        assert report.reason == Report.Reason.ABUSE
        assert report.detail == ""

    def test_requires_login(self, api_client):
        response = api_client.post(URL, payload(target_id=ThreadFactory().pk))
        assert response.status_code == 401

    @pytest.mark.parametrize("target_type", ["thread", "comment"])
    def test_own_content_is_400(self, user, auth_client, target_type):
        target = ThreadFactory(user=user) if target_type == "thread" else CommentFactory(user=user)

        response = auth_client.post(URL, payload(target_type, target.pk))

        assert response.status_code == 400
        assert response.json()["code"] == "own_content"
        assert not Report.objects.exists()

    @pytest.mark.parametrize("target_type", ["thread", "comment"])
    def test_duplicate_is_409(self, user, auth_client, target_type):
        if target_type == "thread":
            target = ThreadFactory()
            ReportFactory(reporter=user, thread=target)
        else:
            target = CommentFactory()
            ReportFactory(reporter=user, thread=None, comment=target)

        response = auth_client.post(URL, payload(target_type, target.pk, reason="OTHER"))

        assert response.status_code == 409
        assert response.json()["code"] == "conflict"
        assert Report.objects.count() == 1

    def test_duplicate_after_dismissal_is_still_409(self, user, auth_client):
        thread = ThreadFactory()
        ReportFactory(reporter=user, thread=thread, status=Report.Status.DISMISSED)
        assert auth_client.post(URL, payload(target_id=thread.pk)).status_code == 409

    def test_other_users_can_report_the_same_target(self, auth_client):
        thread = ThreadFactory()
        ReportFactory(thread=thread)
        assert auth_client.post(URL, payload(target_id=thread.pk)).status_code == 201

    @pytest.mark.parametrize(
        "target",
        [
            "missing_thread",
            "hidden_thread",
            "missing_comment",
            "hidden_comment",
            "comment_in_hidden",
        ],
    )
    def test_missing_or_hidden_target_is_404(self, auth_client, target):
        match target:
            case "missing_thread":
                body = payload("thread", 999999)
            case "hidden_thread":
                body = payload("thread", ThreadFactory(is_hidden=True).pk)
            case "missing_comment":
                body = payload("comment", 999999)
            case "hidden_comment":
                body = payload("comment", CommentFactory(is_hidden=True).pk)
            case _:
                body = payload("comment", CommentFactory(thread=ThreadFactory(is_hidden=True)).pk)

        response = auth_client.post(URL, body)

        assert response.status_code == 404
        assert response.json()["code"] == "not_found"

    @pytest.mark.parametrize(
        ("overrides", "field"),
        [
            ({"reason": "BORING"}, "reason"),
            ({"reason": None}, "reason"),
            ({"detail": "x" * 501}, "detail"),
            ({"target_type": "user"}, "target_type"),
            ({"target_id": "abc"}, "target_id"),
            ({"target_id": 0}, "target_id"),
        ],
    )
    def test_validation_errors_are_keyed_by_field(self, auth_client, overrides, field):
        body = {**payload(target_id=ThreadFactory().pk), **overrides}

        response = auth_client.post(URL, body)

        assert response.status_code == 400
        assert response.json()["code"] == "validation_error"
        assert field in response.json()["details"]

    def test_detail_at_limit_is_ok(self, auth_client):
        thread = ThreadFactory()
        response = auth_client.post(URL, payload(target_id=thread.pk, detail="가" * 500))
        assert response.status_code == 201
