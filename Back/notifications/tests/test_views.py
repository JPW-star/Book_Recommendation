"""Notification center endpoints (spec §4.6)."""

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from conftest import make_auth_client
from core.testing.factories import (
    CommentFactory,
    NotificationFactory,
    ThreadFactory,
    UserFactory,
)
from notifications.models import Notification

pytestmark = pytest.mark.django_db
T = Notification.Type

LIST = reverse("notifications-list")
UNREAD_COUNT = reverse("notifications-unread-count")
READ_ALL = reverse("notifications-read-all")
NOTIFICATION_KEYS = {
    "id",
    "type",
    "actor",
    "thread",
    "comment_id",
    "payload",
    "message",
    "is_read",
    "created_at",
}


def read_url(pk):
    return reverse("notifications-read", args=[pk])


def _aged(*notes):
    """Give notifications strictly increasing created_at in the given order."""
    base = timezone.now() - timedelta(hours=1)
    for i, note in enumerate(notes):
        Notification.objects.filter(pk=note.pk).update(created_at=base + timedelta(minutes=i))
    return notes


class TestPermissions:
    @pytest.mark.parametrize(
        ("method", "url"),
        [
            ("get", LIST),
            ("get", UNREAD_COUNT),
            ("post", READ_ALL),
            ("post", reverse("notifications-read", args=[1])),
        ],
    )
    def test_requires_auth(self, api_client, method, url):
        response = getattr(api_client, method)(url)
        assert response.status_code == 401
        assert response.json()["code"] == "not_authenticated"


class TestList:
    def test_shape_and_newest_first(self, auth_client, user):
        actor = UserFactory(username="alice", rank="R3")
        thread = ThreadFactory(user=user, title="좋은 책")
        older, newer = _aged(
            NotificationFactory(recipient=user, actor=actor, type=T.FOLLOW),
            NotificationFactory(
                recipient=user, actor=actor, type=T.THREAD_LIKE, thread=thread, is_read=True
            ),
        )
        NotificationFactory()  # someone else's

        response = auth_client.get(LIST)

        assert response.status_code == 200
        body = response.json()
        assert body["count"] == 2
        assert [n["id"] for n in body["results"]] == [newer.pk, older.pk]
        first = body["results"][0]
        assert set(first) == NOTIFICATION_KEYS
        assert first["type"] == "THREAD_LIKE"
        assert first["actor"] == {"id": actor.pk, "username": "alice", "rank": "R3"}
        assert first["thread"] == {"id": thread.pk, "title": "좋은 책"}
        assert first["comment_id"] is None
        assert first["payload"] == {}
        assert first["message"] == "alice님이 '좋은 책' 글을 좋아합니다."
        assert first["is_read"] is True
        assert first["created_at"]
        assert body["results"][1]["thread"] is None
        assert body["results"][1]["message"] == "alice님이 회원님을 팔로우하기 시작했습니다."

    def test_system_notification_has_null_actor_and_payload(self, auth_client, user):
        NotificationFactory(
            recipient=user,
            actor=None,
            type=T.BADGE_ACQUIRED,
            payload={"badge": "THREAD_5", "name": "소통의 시작", "icon": "*"},
        )

        result = auth_client.get(LIST).json()["results"][0]

        assert result["actor"] is None
        assert result["payload"] == {"badge": "THREAD_5", "name": "소통의 시작", "icon": "*"}
        assert result["message"] == "새 배지 '소통의 시작'을(를) 획득했습니다."

    def test_deleted_thread_and_comment_become_null(self, auth_client, user):
        thread = ThreadFactory(user=user, title="곧 삭제")
        comment = CommentFactory(thread=thread)
        NotificationFactory(
            recipient=user,
            actor=comment.user,
            type=T.THREAD_COMMENT,
            thread=thread,
            comment=comment,
        )
        assert auth_client.get(LIST).json()["results"][0]["comment_id"] == comment.pk

        thread.delete()  # comment cascades; notification survives with SET_NULL

        result = auth_client.get(LIST).json()["results"][0]
        assert result["thread"] is None
        assert result["comment_id"] is None
        assert "삭제된 글" in result["message"]

    @pytest.mark.parametrize("flag", ["true", "1", "True"])
    def test_unread_filter(self, auth_client, user, flag):
        unread = NotificationFactory(recipient=user)
        NotificationFactory(recipient=user, is_read=True)

        body = auth_client.get(LIST, {"unread": flag}).json()

        assert body["count"] == 1
        assert body["results"][0]["id"] == unread.pk

    @pytest.mark.parametrize("flag", ["false", "0", ""])
    def test_unread_false_lists_everything(self, auth_client, user, flag):
        NotificationFactory(recipient=user)
        NotificationFactory(recipient=user, is_read=True)
        assert auth_client.get(LIST, {"unread": flag}).json()["count"] == 2

    def test_paginated(self, auth_client, user):
        NotificationFactory.create_batch(5, recipient=user)
        body = auth_client.get(LIST, {"page_size": 2}).json()
        assert body["count"] == 5
        assert len(body["results"]) == 2
        assert body["next"]

    @pytest.mark.parametrize("n_items", [3, 15])
    def test_query_count_is_constant(
        self, auth_client, user, n_items, django_assert_max_num_queries
    ):
        for i in range(n_items):
            NotificationFactory(
                recipient=user,
                type=T.THREAD_LIKE if i % 2 else T.FOLLOW,
                thread=ThreadFactory(user=user) if i % 2 else None,
            )

        # auth user + count + page (actor and thread joined)
        with django_assert_max_num_queries(3):
            response = auth_client.get(LIST)
        assert len(response.json()["results"]) == n_items


class TestUnreadCount:
    def test_counts_only_own_unread(self, auth_client, user):
        NotificationFactory.create_batch(3, recipient=user)
        NotificationFactory(recipient=user, is_read=True)
        NotificationFactory()  # someone else's

        response = auth_client.get(UNREAD_COUNT)

        assert response.status_code == 200
        assert response.json() == {"count": 3}


class TestMarkRead:
    def test_marks_own_notification(self, auth_client, user):
        note = NotificationFactory(recipient=user)

        response = auth_client.post(read_url(note.pk))

        assert response.status_code == 204
        assert response.content == b""
        note.refresh_from_db()
        assert note.is_read is True

    def test_already_read_is_still_204(self, auth_client, user):
        note = NotificationFactory(recipient=user, is_read=True)
        assert auth_client.post(read_url(note.pk)).status_code == 204

    def test_other_users_notification_is_404(self, auth_client):
        foreign = NotificationFactory()

        response = auth_client.post(read_url(foreign.pk))

        assert response.status_code == 404
        assert response.json()["code"] == "not_found"
        foreign.refresh_from_db()
        assert foreign.is_read is False

    def test_missing_id_is_404(self, auth_client):
        assert auth_client.post(read_url(999999)).status_code == 404


class TestMarkAllRead:
    def test_marks_only_own(self, auth_client, user):
        NotificationFactory.create_batch(3, recipient=user)
        foreign = NotificationFactory()

        response = auth_client.post(READ_ALL)

        assert response.status_code == 204
        assert not Notification.objects.filter(recipient=user, is_read=False).exists()
        foreign.refresh_from_db()
        assert foreign.is_read is False
        assert auth_client.get(UNREAD_COUNT).json() == {"count": 0}

    def test_nothing_to_mark_is_204(self, auth_client):
        assert auth_client.post(READ_ALL).status_code == 204


class TestFollowFlow:
    def test_follow_appears_in_target_notification_center(self, user):
        target = UserFactory()
        make_auth_client(user).post(reverse("users-follow", args=[target.username]))
        target_client = make_auth_client(target)

        assert target_client.get(UNREAD_COUNT).json() == {"count": 1}
        result = target_client.get(LIST, {"unread": "true"}).json()["results"][0]
        assert result["type"] == "FOLLOW"
        assert result["actor"]["id"] == user.pk
        assert result["message"] == f"{user.username}님이 회원님을 팔로우하기 시작했습니다."

        target_client.post(read_url(result["id"]))
        assert target_client.get(UNREAD_COUNT).json() == {"count": 0}
