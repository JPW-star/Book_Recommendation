from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from conftest import make_auth_client
from core.testing.factories import CommentFactory, ThreadFactory, UserFactory
from gamification.models import ReputationEvent
from notifications.models import Notification
from threads.models import COMMENT_MAX_LENGTH, Comment

pytestmark = pytest.mark.django_db

COMMENT_KEYS = {"id", "thread", "user", "content", "is_owner", "created_at", "updated_at"}


def comments_url(thread) -> str:
    return reverse("threads-comments", args=[thread.pk])


def comment_url(comment) -> str:
    return reverse("comments-detail", args=[comment.pk])


def reputation(user) -> int:
    return User.objects.values_list("reputation", flat=True).get(pk=user.pk)


# ---------------------------------------------------------------------------
# GET /threads/{id}/comments/
# ---------------------------------------------------------------------------
class TestCommentList:
    def test_oldest_first_and_paginated(self, api_client):
        thread = ThreadFactory()
        first = CommentFactory(thread=thread)
        second = CommentFactory(thread=thread)
        Comment.objects.filter(pk=first.pk).update(created_at=timezone.now() - timedelta(days=1))
        CommentFactory()  # another thread

        response = api_client.get(comments_url(thread))

        assert response.status_code == 200
        body = response.json()
        assert body["count"] == 2
        assert [c["id"] for c in body["results"]] == [first.pk, second.pk]
        item = body["results"][0]
        assert set(item) == COMMENT_KEYS
        assert item["thread"] == thread.pk
        assert item["user"] == {
            "id": first.user.pk,
            "username": first.user.username,
            "rank": first.user.rank,
        }
        assert item["is_owner"] is False

    def test_is_owner(self, user, auth_client):
        thread = ThreadFactory()
        mine = CommentFactory(thread=thread, user=user)
        CommentFactory(thread=thread)

        results = auth_client.get(comments_url(thread)).json()["results"]

        assert {c["id"]: c["is_owner"] for c in results}[mine.pk] is True
        assert [c["is_owner"] for c in results].count(True) == 1

    def test_hidden_comments_excluded_for_non_staff(self, auth_client):
        thread = ThreadFactory()
        visible = CommentFactory(thread=thread)
        CommentFactory(thread=thread, is_hidden=True)

        results = auth_client.get(comments_url(thread)).json()["results"]

        assert [c["id"] for c in results] == [visible.pk]
        assert "is_hidden" not in results[0]

    def test_staff_sees_hidden_comments_with_flag(self, staff_client):
        thread = ThreadFactory()
        visible = CommentFactory(thread=thread)
        hidden = CommentFactory(thread=thread, is_hidden=True)

        results = staff_client.get(comments_url(thread)).json()["results"]

        assert {c["id"]: c["is_hidden"] for c in results} == {visible.pk: False, hidden.pk: True}

    def test_hidden_or_unknown_thread_is_404(self, api_client, staff_client):
        hidden = ThreadFactory(is_hidden=True)
        assert api_client.get(comments_url(hidden)).status_code == 404
        assert staff_client.get(comments_url(hidden)).status_code == 200
        assert api_client.get(reverse("threads-comments", args=[999999])).status_code == 404


# ---------------------------------------------------------------------------
# POST /threads/{id}/comments/
# ---------------------------------------------------------------------------
class TestCommentCreate:
    def test_creates_comment(self, user, auth_client):
        thread = ThreadFactory()

        response = auth_client.post(comments_url(thread), {"content": "  좋은 글이네요  "})

        assert response.status_code == 201
        body = response.json()
        assert set(body) == COMMENT_KEYS
        assert body["content"] == "좋은 글이네요"
        assert body["is_owner"] is True
        assert body["user"]["id"] == user.pk
        assert Comment.objects.get(pk=body["id"]).thread == thread

    def test_awards_points_and_notifies_thread_owner(self, user, auth_client):
        thread = ThreadFactory()

        body = auth_client.post(comments_url(thread), {"content": "댓글"}).json()

        assert reputation(user) == 3
        notification = Notification.objects.get(
            recipient=thread.user, type=Notification.Type.THREAD_COMMENT
        )
        assert notification.actor == user
        assert notification.thread == thread
        assert notification.comment_id == body["id"]

    def test_own_thread_comment_does_not_notify_self(self, user, auth_client):
        thread = ThreadFactory(user=user)
        auth_client.post(comments_url(thread), {"content": "셀프 댓글"})
        assert not Notification.objects.filter(
            recipient=user, type=Notification.Type.THREAD_COMMENT
        ).exists()

    def test_max_length_boundary(self, auth_client):
        thread = ThreadFactory()
        ok = auth_client.post(comments_url(thread), {"content": "가" * COMMENT_MAX_LENGTH})
        too_long = auth_client.post(
            comments_url(thread), {"content": "가" * (COMMENT_MAX_LENGTH + 1)}
        )
        assert ok.status_code == 201
        assert too_long.status_code == 400
        assert "content" in too_long.json()["details"]

    @pytest.mark.parametrize("content", ["", "   "])
    def test_blank_is_400(self, auth_client, content):
        response = auth_client.post(comments_url(ThreadFactory()), {"content": content})
        assert response.status_code == 400
        assert "content" in response.json()["details"]

    def test_requires_login(self, api_client):
        response = api_client.post(comments_url(ThreadFactory()), {"content": "x"})
        assert response.status_code == 401

    def test_hidden_thread_is_404(self, auth_client):
        thread = ThreadFactory(is_hidden=True)
        response = auth_client.post(comments_url(thread), {"content": "x"})
        assert response.status_code == 404
        assert not Comment.objects.exists()


# ---------------------------------------------------------------------------
# PATCH /comments/{id}/
# ---------------------------------------------------------------------------
class TestCommentUpdate:
    def test_owner_can_edit(self, user, auth_client):
        comment = CommentFactory(user=user, content="before")

        response = auth_client.patch(comment_url(comment), {"content": "after"})

        assert response.status_code == 200
        assert response.json()["content"] == "after"
        assert response.json()["is_owner"] is True
        comment.refresh_from_db()
        assert comment.content == "after"

    @pytest.mark.parametrize("who", ["other", "thread_owner", "staff"])
    def test_only_comment_owner_can_edit(self, who, other_user, staff_user):
        thread_owner = UserFactory()
        comment = CommentFactory(thread=ThreadFactory(user=thread_owner), content="before")
        actor = {"other": other_user, "thread_owner": thread_owner, "staff": staff_user}[who]

        response = make_auth_client(actor).patch(comment_url(comment), {"content": "after"})

        assert response.status_code == 403
        comment.refresh_from_db()
        assert comment.content == "before"

    def test_anonymous_is_401(self, api_client):
        comment = CommentFactory()
        assert api_client.patch(comment_url(comment), {"content": "x"}).status_code == 401

    def test_validation(self, user, auth_client):
        comment = CommentFactory(user=user)
        assert auth_client.patch(comment_url(comment), {"content": " "}).status_code == 400
        assert auth_client.patch(comment_url(comment), {}).status_code == 400

    def test_hidden_comment_is_404_for_owner(self, user, auth_client):
        comment = CommentFactory(user=user, is_hidden=True)
        assert auth_client.patch(comment_url(comment), {"content": "x"}).status_code == 404

    def test_comment_in_hidden_thread_is_404(self, user, auth_client):
        comment = CommentFactory(user=user, thread=ThreadFactory(is_hidden=True))
        assert auth_client.patch(comment_url(comment), {"content": "x"}).status_code == 404

    def test_get_is_not_allowed(self, user, auth_client):
        comment = CommentFactory(user=user)
        assert auth_client.get(comment_url(comment)).status_code == 405


# ---------------------------------------------------------------------------
# DELETE /comments/{id}/
# ---------------------------------------------------------------------------
class TestCommentDelete:
    @pytest.mark.parametrize("who", ["comment_owner", "thread_owner", "staff"])
    def test_allowed(self, who, staff_user):
        comment_owner = UserFactory()
        thread_owner = UserFactory()
        comment = CommentFactory(user=comment_owner, thread=ThreadFactory(user=thread_owner))
        actor = {"comment_owner": comment_owner, "thread_owner": thread_owner, "staff": staff_user}

        response = make_auth_client(actor[who]).delete(comment_url(comment))

        assert response.status_code == 204
        assert not Comment.objects.filter(pk=comment.pk).exists()

    def test_other_user_is_403(self, other_user):
        comment = CommentFactory()
        response = make_auth_client(other_user).delete(comment_url(comment))
        assert response.status_code == 403
        assert Comment.objects.filter(pk=comment.pk).exists()

    def test_anonymous_is_401(self, api_client):
        assert api_client.delete(comment_url(CommentFactory())).status_code == 401

    def test_staff_can_delete_hidden(self, staff_client):
        comment = CommentFactory(is_hidden=True)
        assert staff_client.delete(comment_url(comment)).status_code == 204

    def test_create_delete_loop_does_not_farm_points(self, user, auth_client):
        thread = ThreadFactory()
        for _ in range(3):
            body = auth_client.post(comments_url(thread), {"content": "댓글"}).json()
            assert reputation(user) == 3
            response = auth_client.delete(reverse("comments-detail", args=[body["id"]]))
            assert response.status_code == 204
            assert reputation(user) == 0
        assert not ReputationEvent.objects.filter(user=user, kind="COMMENT").exists()

    def test_thread_owner_deleting_revokes_commenter_points(self, user, auth_client, other_user):
        thread = ThreadFactory(user=user)
        comment_id = (
            make_auth_client(other_user).post(comments_url(thread), {"content": "x"}).json()["id"]
        )
        assert reputation(other_user) == 3

        auth_client.delete(reverse("comments-detail", args=[comment_id]))

        assert reputation(other_user) == 0
        assert reputation(user) == 0
