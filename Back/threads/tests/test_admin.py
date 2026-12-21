"""Django admin goes through the services: deletes revoke points, hiding is read-only."""

import pytest
from django.test import Client
from django.urls import reverse

from accounts.models import User
from core.testing.factories import BookFactory, UserFactory
from gamification.models import ReputationEvent
from notifications.models import Notification
from threads import services
from threads.models import Comment, Thread, ThreadLike

pytestmark = pytest.mark.django_db


def rep(user) -> int:
    return User.objects.get(pk=user.pk).reputation


@pytest.fixture
def admin_client():
    client = Client()
    client.force_login(UserFactory(is_staff=True, is_superuser=True))
    return client


@pytest.fixture
def content():
    author, commenter, liker = UserFactory(), UserFactory(), UserFactory()
    thread = services.create_thread(author, book=BookFactory(), title="t", content="c")
    comment = services.create_comment(thread, commenter, content="hi")
    services.like_thread(thread, liker)
    return thread, comment, author, commenter, liker


def test_admin_delete_thread_revokes_points(admin_client, content):
    thread, _, author, commenter, _ = content
    assert (rep(author), rep(commenter)) == (11, 3)

    response = admin_client.post(
        reverse("admin:threads_thread_delete", args=[thread.pk]), {"post": "yes"}
    )

    assert response.status_code == 302
    assert not Thread.objects.filter(pk=thread.pk).exists()
    assert (rep(author), rep(commenter)) == (0, 0)
    assert not Notification.objects.filter(type="THREAD_COMMENT").exists()


def test_admin_bulk_delete_threads_revokes_points(admin_client, content):
    thread, _, author, commenter, _ = content
    second = services.create_thread(author, book=BookFactory(), title="t2", content="c")

    response = admin_client.post(
        reverse("admin:threads_thread_changelist"),
        {"action": "delete_selected", "_selected_action": [thread.pk, second.pk], "post": "yes"},
    )

    assert response.status_code == 302
    assert not Thread.objects.exists()
    assert (rep(author), rep(commenter)) == (0, 0)
    assert not ReputationEvent.objects.filter(kind__in=["THREAD", "COMMENT"]).exists()


def test_admin_delete_comment_revokes_points(admin_client, content):
    _, comment, _, commenter, _ = content

    admin_client.post(reverse("admin:threads_comment_delete", args=[comment.pk]), {"post": "yes"})

    assert not Comment.objects.filter(pk=comment.pk).exists()
    assert rep(commenter) == 0


def test_admin_delete_like_revokes_points(admin_client, content):
    thread, _, author, _, liker = content
    like = ThreadLike.objects.get(thread=thread, user=liker)

    admin_client.post(reverse("admin:threads_threadlike_delete", args=[like.pk]), {"post": "yes"})

    assert not ThreadLike.objects.exists()
    assert rep(author) == 10


def test_is_hidden_is_read_only_in_admin(admin_client, content):
    thread, comment, *_ = content
    changelist = admin_client.get(reverse("admin:threads_thread_changelist"))
    assert b'name="form-0-is_hidden"' not in changelist.content  # no list_editable

    url = reverse("admin:threads_thread_change", args=[thread.pk])
    page = admin_client.get(url)
    assert page.status_code == 200
    assert b'name="is_hidden"' not in page.content
    admin_client.post(url, {"title": "edited", "content": "c", "is_hidden": "on"})
    thread.refresh_from_db()
    assert thread.title == "edited"
    assert thread.is_hidden is False

    comment_page = admin_client.get(reverse("admin:threads_comment_change", args=[comment.pk]))
    assert b'name="is_hidden"' not in comment_page.content


def test_admin_cannot_add_content(admin_client):
    for name in ("thread", "comment", "threadlike"):
        response = admin_client.get(reverse(f"admin:threads_{name}_add"))
        assert response.status_code == 403


def test_admin_delete_user_goes_through_account_deletion(admin_client, content):
    _thread, _, author, commenter, liker = content

    admin_client.post(reverse("admin:accounts_user_delete", args=[author.pk]), {"post": "yes"})

    assert not User.objects.filter(pk=author.pk).exists()
    assert rep(commenter) == 0  # their comment vanished with the author's thread

    admin_client.post(
        reverse("admin:accounts_user_changelist"),
        {"action": "delete_selected", "_selected_action": [liker.pk], "post": "yes"},
    )
    assert not User.objects.filter(pk=liker.pk).exists()


def test_ledger_admin_cannot_add_or_edit_and_deleting_takes_points_back(admin_client, content):
    _, _, author, *_ = content
    assert admin_client.get(reverse("admin:gamification_reputationevent_add")).status_code == 403
    event = ReputationEvent.objects.get(user=author, kind="LIKE_RECEIVED")
    change = admin_client.post(
        reverse("admin:gamification_reputationevent_change", args=[event.pk]), {"points": 999}
    )
    assert change.status_code == 403
    assert rep(author) == 11

    delete = reverse("admin:gamification_reputationevent_delete", args=[event.pk])
    assert admin_client.post(delete, {"post": "yes"}).status_code == 302

    assert not ReputationEvent.objects.filter(pk=event.pk).exists()
    assert rep(author) == 10
