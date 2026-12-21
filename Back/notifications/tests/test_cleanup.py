"""Like/comment notifications disappear with the content they are about (spec §4.6)."""

import pytest
from django.urls import reverse

from accounts.services import delete_account, follow_user
from conftest import make_auth_client
from core.testing.factories import BookFactory, UserFactory
from moderation.services import ACTION_HIDE, create_report, resolve_report
from notifications.models import Notification
from threads import services as thread_services

pytestmark = pytest.mark.django_db
Type = Notification.Type


def received(user, type_=None):
    qs = Notification.objects.filter(recipient=user)
    return qs.filter(type=type_) if type_ else qs


@pytest.fixture
def people():
    return UserFactory(username="seojun"), UserFactory(username="minji")


@pytest.fixture
def thread(people):
    owner, _ = people
    return thread_services.create_thread(owner, book=BookFactory(), title="t", content="c")


def test_deleting_a_comment_through_the_api_removes_its_notification(people, thread):
    owner, minji = people
    keep = thread_services.create_comment(thread, minji, content="first")
    gone = thread_services.create_comment(thread, minji, content="second")
    assert received(owner, Type.THREAD_COMMENT).count() == 2
    owner_client = make_auth_client(owner)
    unread_before = owner_client.get(reverse("notifications-unread-count")).json()["count"]

    response = make_auth_client(minji).delete(reverse("comments-detail", args=[gone.pk]))

    assert response.status_code == 204
    remaining = received(owner, Type.THREAD_COMMENT)
    assert list(remaining.values_list("comment_id", flat=True)) == [keep.pk]
    unread = owner_client.get(reverse("notifications-unread-count")).json()["count"]
    assert unread == unread_before - 1


def test_deleting_a_thread_removes_its_like_and_comment_notifications(people, thread):
    owner, minji = people
    thread_services.like_thread(thread, minji)
    thread_services.create_comment(thread, minji, content="hi")
    follow_user(minji, owner)
    other = thread_services.create_thread(owner, book=BookFactory(), title="t2", content="c")
    thread_services.like_thread(other, minji)

    thread_services.delete_thread(thread)

    social = received(owner).filter(type__in=[Type.FOLLOW, Type.THREAD_LIKE, Type.THREAD_COMMENT])
    types = sorted(social.values_list("type", flat=True))
    assert types == sorted([Type.FOLLOW, Type.THREAD_LIKE])  # FOLLOW + the other thread's like
    assert received(owner, Type.THREAD_LIKE).get().thread_id == other.pk


def test_content_hidden_notifications_are_kept(people, thread):
    owner, minji = people
    staff = UserFactory(is_staff=True)
    comment = thread_services.create_comment(thread, owner, content="mine")
    report = create_report(minji, target_type="comment", target_id=comment.pk, reason="SPAM")
    resolve_report(report.pk, staff, ACTION_HIDE)
    assert received(owner, Type.CONTENT_HIDDEN).count() == 1

    thread_services.delete_comment(comment)
    thread_services.delete_thread(thread)

    hidden = received(owner, Type.CONTENT_HIDDEN).get()
    assert hidden.comment_id is None
    assert hidden.thread_id is None


def test_account_deletion_removes_the_notifications_its_content_caused(people, thread):
    owner, minji = people
    thread_services.create_comment(thread, minji, content="hi")
    thread_services.like_thread(thread, minji)
    follow_user(minji, owner)
    minji_thread = thread_services.create_thread(minji, book=BookFactory(), title="m", content="c")
    thread_services.create_comment(minji_thread, owner, content="reply")
    assert received(minji, Type.THREAD_COMMENT).count() == 1

    delete_account(minji)

    assert not received(owner, Type.THREAD_COMMENT).exists()
    assert not received(owner, Type.THREAD_LIKE).exists()
    assert received(owner, Type.FOLLOW).count() == 1  # FOLLOW stays (actor -> null)


def test_deleting_the_thread_authors_account_cleans_commenters_view(people, thread):
    owner, minji = people
    thread_services.create_comment(thread, owner, content="self")  # no self-notification
    reply_thread = thread_services.create_thread(minji, book=BookFactory(), title="m", content="c")
    thread_services.create_comment(reply_thread, owner, content="hello")

    delete_account(owner)

    assert not received(minji, Type.THREAD_COMMENT).exists()
