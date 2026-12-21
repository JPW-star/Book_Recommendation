import pytest
from django.urls import reverse

from accounts.models import User
from conftest import make_auth_client
from core.testing.factories import ThreadFactory, ThreadLikeFactory
from gamification.models import ReputationEvent
from notifications.models import Notification
from threads.models import ThreadLike

pytestmark = pytest.mark.django_db


def like_url(thread) -> str:
    return reverse("threads-like", args=[thread.pk])


def reputation(user) -> int:
    return User.objects.values_list("reputation", flat=True).get(pk=user.pk)


def like_notifications(recipient):
    return Notification.objects.filter(recipient=recipient, type=Notification.Type.THREAD_LIKE)


class TestLike:
    def test_like_is_idempotent(self, user, auth_client):
        thread = ThreadFactory()
        ThreadLikeFactory(thread=thread)

        first = auth_client.post(like_url(thread))
        second = auth_client.post(like_url(thread))

        assert first.status_code == 200
        assert first.json() == {"liked": True, "like_count": 2}
        assert second.json() == {"liked": True, "like_count": 2}
        assert ThreadLike.objects.filter(thread=thread, user=user).count() == 1

    def test_like_awards_owner_once_and_notifies(self, user, auth_client):
        thread = ThreadFactory()

        auth_client.post(like_url(thread))
        auth_client.post(like_url(thread))

        assert reputation(thread.user) == 1
        notification = like_notifications(thread.user).get()
        assert notification.actor == user
        assert notification.thread == thread

    def test_unlike_is_idempotent_and_revokes_points(self, user, auth_client):
        thread = ThreadFactory()
        auth_client.post(like_url(thread))

        first = auth_client.delete(like_url(thread))
        second = auth_client.delete(like_url(thread))

        assert first.status_code == 200
        assert first.json() == {"liked": False, "like_count": 0}
        assert second.json() == {"liked": False, "like_count": 0}
        assert reputation(thread.user) == 0
        assert not ReputationEvent.objects.filter(kind="LIKE_RECEIVED").exists()

    def test_like_toggle_does_not_farm_points_or_spam(self, auth_client):
        thread = ThreadFactory()
        for _ in range(3):
            auth_client.post(like_url(thread))
            auth_client.delete(like_url(thread))
        auth_client.post(like_url(thread))

        assert reputation(thread.user) == 1
        assert like_notifications(thread.user).count() == 1

    def test_self_like_gives_no_points_or_notification(self, user, auth_client):
        thread = ThreadFactory(user=user)

        response = auth_client.post(like_url(thread))

        assert response.json() == {"liked": True, "like_count": 1}
        assert reputation(user) == 0
        assert not Notification.objects.filter(recipient=user).exists()

    def test_requires_login(self, api_client):
        thread = ThreadFactory()
        assert api_client.post(like_url(thread)).status_code == 401
        assert api_client.delete(like_url(thread)).status_code == 401

    def test_hidden_or_unknown_thread_is_404(self, auth_client):
        hidden = ThreadFactory(is_hidden=True)
        assert auth_client.post(like_url(hidden)).status_code == 404
        assert auth_client.post(reverse("threads-like", args=[999999])).status_code == 404

    def test_like_shows_up_in_detail(self, other_user):
        thread = ThreadFactory()
        client = make_auth_client(other_user)
        client.post(like_url(thread))

        body = client.get(reverse("threads-detail", args=[thread.pk])).json()

        assert body["is_liked"] is True
        assert body["like_count"] == 1
