from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from conftest import make_auth_client
from core.testing.factories import (
    BookFactory,
    CommentFactory,
    FollowFactory,
    ShelfEntryFactory,
    ThreadFactory,
    ThreadLikeFactory,
    UserFactory,
)
from gamification.models import ReputationEvent
from notifications.models import Notification
from threads.models import Thread

pytestmark = pytest.mark.django_db

LIST = reverse("threads-list")
TOP = reverse("threads-top")

THREAD_LIST_KEYS = {
    "id",
    "title",
    "excerpt",
    "book",
    "user",
    "read_date",
    "like_count",
    "comment_count",
    "is_liked",
    "created_at",
    "updated_at",
}
THREAD_DETAIL_KEYS = (THREAD_LIST_KEYS - {"excerpt"}) | {"content", "is_owner", "my_rating"}


def detail_url(thread) -> str:
    return reverse("threads-detail", args=[thread.pk])


def user_threads_url(username: str) -> str:
    return reverse("users-threads", args=[username])


def ids(response) -> list[int]:
    return [item["id"] for item in response.json()["results"]]


def set_created_at(thread, when) -> None:
    Thread.objects.filter(pk=thread.pk).update(created_at=when)


def reputation(user) -> int:
    return User.objects.values_list("reputation", flat=True).get(pk=user.pk)


# ---------------------------------------------------------------------------
# GET /threads/
# ---------------------------------------------------------------------------
class TestThreadList:
    def test_paginated_thread_list_shape(self, api_client):
        thread = ThreadFactory(read_date=timezone.localdate())
        ThreadLikeFactory.create_batch(2, thread=thread)
        CommentFactory.create_batch(3, thread=thread)

        response = api_client.get(LIST)

        assert response.status_code == 200
        body = response.json()
        assert set(body) == {"count", "next", "previous", "results"}
        assert body["count"] == 1
        item = body["results"][0]
        assert set(item) == THREAD_LIST_KEYS
        assert item["book"] == {
            "id": thread.book.pk,
            "title": thread.book.title,
            "author": thread.book.author,
            "cover": thread.book.cover,
        }
        assert item["user"] == {
            "id": thread.user.pk,
            "username": thread.user.username,
            "rank": thread.user.rank,
        }
        assert item["like_count"] == 2
        assert item["comment_count"] == 3
        assert item["is_liked"] is False

    def test_excerpt_collapses_whitespace_and_truncates(self, api_client):
        ThreadFactory(content="첫 줄\n\n   둘째   줄\t끝")
        ThreadFactory(content="가" * 500)

        results = api_client.get(LIST).json()["results"]

        excerpts = {len(r["excerpt"]): r["excerpt"] for r in results}
        assert "첫 줄 둘째 줄 끝" in excerpts.values()
        long_excerpt = excerpts[200]
        assert long_excerpt.endswith("…")
        assert long_excerpt.startswith("가" * 100)

    def test_default_ordering_is_newest_first(self, api_client):
        old = ThreadFactory()
        new = ThreadFactory()
        set_created_at(old, timezone.now() - timedelta(days=1))

        assert ids(api_client.get(LIST)) == [new.pk, old.pk]

    def test_ordering_by_like_count(self, api_client):
        popular = ThreadFactory()
        plain = ThreadFactory()
        newest = ThreadFactory()
        ThreadLikeFactory.create_batch(3, thread=popular)
        ThreadLikeFactory(thread=plain)
        set_created_at(popular, timezone.now() - timedelta(days=2))
        set_created_at(plain, timezone.now() - timedelta(days=1))

        response = api_client.get(LIST, {"ordering": "-like_count"})

        assert ids(response) == [popular.pk, plain.pk, newest.pk]
        assert [r["like_count"] for r in response.json()["results"]] == [3, 1, 0]

    def test_invalid_ordering_is_400(self, api_client):
        response = api_client.get(LIST, {"ordering": "title"})
        assert response.status_code == 400
        assert response.json()["code"] == "validation_error"
        assert "ordering" in response.json()["details"]

    def test_empty_params_are_ignored(self, api_client):
        ThreadFactory()
        response = api_client.get(LIST, {"book": "", "search": "", "ordering": ""})
        assert response.status_code == 200
        assert response.json()["count"] == 1

    def test_filter_by_book(self, api_client):
        book = BookFactory()
        mine = ThreadFactory(book=book)
        ThreadFactory()

        assert ids(api_client.get(LIST, {"book": book.pk})) == [mine.pk]

    def test_filter_by_username_is_case_insensitive(self, api_client):
        author = UserFactory(username="Reader_01")
        mine = ThreadFactory(user=author)
        ThreadFactory()

        assert ids(api_client.get(LIST, {"user": "reader_01"})) == [mine.pk]
        assert ids(api_client.get(LIST, {"user": "nobody"})) == []

    def test_search_title_and_content(self, api_client):
        by_title = ThreadFactory(title="데미안을 읽고")
        by_content = ThreadFactory(content="싱클레어와 데미안의 대화가 좋았다")
        ThreadFactory(title="다른 책", content="관계없음")

        assert set(ids(api_client.get(LIST, {"search": "데미안"}))) == {by_title.pk, by_content.pk}

    def test_following_feed(self, user, auth_client):
        followed = UserFactory()
        FollowFactory(follower=user, following=followed)
        theirs = ThreadFactory(user=followed)
        ThreadFactory()  # stranger
        ThreadFactory(user=user)  # own threads are not part of the following feed

        assert ids(auth_client.get(LIST, {"feed": "following"})) == [theirs.pk]

    def test_following_feed_requires_login(self, api_client):
        response = api_client.get(LIST, {"feed": "following"})
        assert response.status_code == 401
        assert response.json()["code"] == "not_authenticated"

    def test_is_liked_reflects_viewer(self, user, auth_client):
        liked = ThreadFactory()
        not_liked = ThreadFactory()
        ThreadLikeFactory(user=user, thread=liked)
        ThreadLikeFactory(thread=not_liked)

        results = {r["id"]: r["is_liked"] for r in auth_client.get(LIST).json()["results"]}

        assert results == {liked.pk: True, not_liked.pk: False}

    def test_hidden_threads_and_comments_are_excluded(self, auth_client):
        visible = ThreadFactory()
        ThreadFactory(is_hidden=True)
        CommentFactory(thread=visible)
        CommentFactory(thread=visible, is_hidden=True)

        response = auth_client.get(LIST)

        assert ids(response) == [visible.pk]
        item = response.json()["results"][0]
        assert item["comment_count"] == 1
        assert "is_hidden" not in item

    def test_staff_sees_hidden_threads_with_flag(self, staff_client):
        visible = ThreadFactory()
        hidden = ThreadFactory(is_hidden=True)

        results = {r["id"]: r["is_hidden"] for r in staff_client.get(LIST).json()["results"]}

        assert results == {visible.pk: False, hidden.pk: True}


# ---------------------------------------------------------------------------
# POST /threads/
# ---------------------------------------------------------------------------
class TestThreadCreate:
    def payload(self, book, **overrides):
        return {"book": book.pk, "title": "제목", "content": "본문", **overrides}

    def test_creates_thread_and_returns_detail(self, user, auth_client):
        book = BookFactory()
        today = timezone.localdate().isoformat()

        response = auth_client.post(LIST, self.payload(book, read_date=today))

        assert response.status_code == 201
        body = response.json()
        assert set(body) == THREAD_DETAIL_KEYS
        assert body["book"]["id"] == book.pk
        assert body["user"]["id"] == user.pk
        assert body["read_date"] == today
        assert body["is_owner"] is True
        assert body["like_count"] == 0
        assert body["my_rating"] is None
        thread = Thread.objects.get(pk=body["id"])
        assert thread.user == user
        assert thread.book == book

    def test_awards_reputation_once(self, user, auth_client):
        auth_client.post(LIST, self.payload(BookFactory()))

        assert reputation(user) == 10
        assert ReputationEvent.objects.filter(user=user, kind="THREAD").count() == 1
        # first thread badge (seeded by migration) is granted with a notification
        assert Notification.objects.filter(
            recipient=user, type=Notification.Type.BADGE_ACQUIRED
        ).exists()

    def test_requires_login(self, api_client):
        response = api_client.post(LIST, self.payload(BookFactory()))
        assert response.status_code == 401

    def test_unknown_book_is_400(self, auth_client):
        response = auth_client.post(LIST, {"book": 999999, "title": "t", "content": "c"})
        assert response.status_code == 400
        assert response.json()["details"]["book"] == ["존재하지 않는 도서입니다."]

    def test_future_read_date_is_400(self, auth_client):
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        response = auth_client.post(LIST, self.payload(BookFactory(), read_date=tomorrow))
        assert response.status_code == 400
        assert "read_date" in response.json()["details"]

    @pytest.mark.parametrize(
        ("field", "value"),
        [("title", ""), ("title", "   "), ("content", ""), ("title", "x" * 201)],
    )
    def test_invalid_fields(self, auth_client, field, value):
        response = auth_client.post(LIST, self.payload(BookFactory(), **{field: value}))
        assert response.status_code == 400
        assert field in response.json()["details"]
        assert not Thread.objects.exists()


# ---------------------------------------------------------------------------
# GET /threads/top/
# ---------------------------------------------------------------------------
class TestTopThreads:
    def test_recent_threads_by_likes_then_newest(self, api_client):
        now = timezone.now()
        a = ThreadFactory()
        b = ThreadFactory()
        c = ThreadFactory()
        ThreadLikeFactory.create_batch(2, thread=b)
        set_created_at(a, now - timedelta(days=3))
        set_created_at(c, now - timedelta(days=1))
        old_popular = ThreadFactory()
        ThreadLikeFactory.create_batch(10, thread=old_popular)
        set_created_at(old_popular, now - timedelta(days=60))

        response = api_client.get(TOP)

        assert response.status_code == 200
        # 3 recent ones (b by likes, then c newer than a), filled with the all-time pick
        assert [t["id"] for t in response.json()] == [b.pk, c.pk, a.pk, old_popular.pk]

    def test_limited_to_five_recent(self, api_client):
        now = timezone.now()
        recent = ThreadFactory.create_batch(6)
        for i, thread in enumerate(recent):
            ThreadLikeFactory.create_batch(i, thread=thread)
        old = ThreadFactory()
        ThreadLikeFactory.create_batch(20, thread=old)
        set_created_at(old, now - timedelta(days=31))

        body = api_client.get(TOP).json()

        assert [t["id"] for t in body] == [t.pk for t in reversed(recent)][:5]
        assert set(body[0]) == THREAD_LIST_KEYS

    def test_excludes_hidden(self, api_client):
        ThreadFactory(is_hidden=True)
        assert api_client.get(TOP).json() == []


# ---------------------------------------------------------------------------
# GET /threads/{id}/
# ---------------------------------------------------------------------------
class TestThreadDetail:
    def test_detail_shape(self, api_client):
        thread = ThreadFactory(content="전체 본문")
        response = api_client.get(detail_url(thread))
        assert response.status_code == 200
        body = response.json()
        assert set(body) == THREAD_DETAIL_KEYS
        assert body["content"] == "전체 본문"
        assert body["is_owner"] is False
        assert body["is_liked"] is False

    def test_my_rating_is_the_authors_rating(self, user, auth_client):
        thread = ThreadFactory()
        ShelfEntryFactory(user=thread.user, book=thread.book, status="READ", rating=4)
        ShelfEntryFactory(user=user, book=thread.book, status="READ", rating=1)

        body = auth_client.get(detail_url(thread)).json()

        assert body["my_rating"] == 4

    def test_is_owner_and_is_liked(self, user, auth_client):
        thread = ThreadFactory(user=user)
        ThreadLikeFactory(user=user, thread=thread)

        body = auth_client.get(detail_url(thread)).json()

        assert body["is_owner"] is True
        assert body["is_liked"] is True
        assert body["like_count"] == 1

    def test_unknown_is_404(self, api_client):
        response = api_client.get(reverse("threads-detail", args=[123456]))
        assert response.status_code == 404
        assert response.json()["code"] == "not_found"

    def test_hidden_is_404_even_for_the_author(self, user, auth_client, api_client):
        thread = ThreadFactory(user=user, is_hidden=True)
        assert api_client.get(detail_url(thread)).status_code == 404
        assert auth_client.get(detail_url(thread)).status_code == 404

    def test_staff_sees_hidden(self, staff_client):
        thread = ThreadFactory(is_hidden=True)
        response = staff_client.get(detail_url(thread))
        assert response.status_code == 200
        assert response.json()["is_hidden"] is True


# ---------------------------------------------------------------------------
# PATCH /threads/{id}/
# ---------------------------------------------------------------------------
class TestThreadUpdate:
    def test_owner_patch_returns_200_with_detail(self, user, auth_client):
        """Regression: the old PUT saved and then crashed with a 500 (serializer w/o context)."""
        thread = ThreadFactory(user=user, title="이전", content="이전 본문")
        ThreadLikeFactory(thread=thread)

        response = auth_client.patch(detail_url(thread), {"title": "수정됨"})

        assert response.status_code == 200
        body = response.json()
        assert set(body) == THREAD_DETAIL_KEYS
        assert body["title"] == "수정됨"
        assert body["content"] == "이전 본문"
        assert body["like_count"] == 1
        assert body["is_owner"] is True
        thread.refresh_from_db()
        assert thread.title == "수정됨"

    def test_book_is_immutable(self, user, auth_client):
        thread = ThreadFactory(user=user)
        original_book = thread.book
        other_book = BookFactory()

        response = auth_client.patch(detail_url(thread), {"book": other_book.pk, "title": "x"})

        assert response.status_code == 400
        assert "book" in response.json()["details"]
        thread.refresh_from_db()
        assert thread.book == original_book
        assert thread.title != "x"

    def test_clear_read_date(self, user, auth_client):
        thread = ThreadFactory(user=user, read_date=timezone.localdate())
        response = auth_client.patch(detail_url(thread), {"read_date": None})
        assert response.status_code == 200
        assert response.json()["read_date"] is None

    def test_future_read_date_is_400(self, user, auth_client):
        thread = ThreadFactory(user=user)
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        response = auth_client.patch(detail_url(thread), {"read_date": tomorrow})
        assert response.status_code == 400

    def test_put_is_not_allowed(self, user, auth_client):
        thread = ThreadFactory(user=user)
        response = auth_client.put(detail_url(thread), {"title": "t", "content": "c"})
        assert response.status_code == 405

    @pytest.mark.parametrize("who", ["other", "staff"])
    def test_non_owner_patch_is_403(self, who, other_user, staff_user):
        thread = ThreadFactory()
        client = make_auth_client(other_user if who == "other" else staff_user)

        response = client.patch(detail_url(thread), {"title": "hacked"})

        assert response.status_code == 403
        assert response.json()["code"] == "permission_denied"
        thread.refresh_from_db()
        assert thread.title != "hacked"

    def test_anonymous_patch_is_401(self, api_client):
        thread = ThreadFactory()
        assert api_client.patch(detail_url(thread), {"title": "x"}).status_code == 401


# ---------------------------------------------------------------------------
# DELETE /threads/{id}/
# ---------------------------------------------------------------------------
class TestThreadDelete:
    @pytest.mark.parametrize("who", ["owner", "staff"])
    def test_owner_or_staff_can_delete(self, who, user, staff_user):
        thread = ThreadFactory(user=user)
        client = make_auth_client(user if who == "owner" else staff_user)

        response = client.delete(detail_url(thread))

        assert response.status_code == 204
        assert response.content == b""
        assert not Thread.objects.filter(pk=thread.pk).exists()

    def test_staff_can_delete_hidden(self, staff_client):
        thread = ThreadFactory(is_hidden=True)
        assert staff_client.delete(detail_url(thread)).status_code == 204

    def test_other_user_is_403(self, other_user):
        thread = ThreadFactory()
        response = make_auth_client(other_user).delete(detail_url(thread))
        assert response.status_code == 403
        assert Thread.objects.filter(pk=thread.pk).exists()

    def test_anonymous_is_401(self, api_client):
        thread = ThreadFactory()
        assert api_client.delete(detail_url(thread)).status_code == 401

    def test_create_delete_loop_does_not_farm_reputation(self, user, auth_client):
        """Regression: reputation used to be farmable by creating and deleting threads."""
        book = BookFactory()
        for _ in range(3):
            created = auth_client.post(LIST, {"book": book.pk, "title": "t", "content": "c"})
            assert reputation(user) == 10
            thread_id = created.json()["id"]
            assert (
                auth_client.delete(reverse("threads-detail", args=[thread_id])).status_code == 204
            )
            assert reputation(user) == 0
        assert not ReputationEvent.objects.filter(user=user, kind="THREAD").exists()

    def test_delete_revokes_like_and_comment_points(self, user, auth_client, other_user):
        thread = auth_client.post(
            LIST, {"book": BookFactory().pk, "title": "t", "content": "c"}
        ).json()
        other = make_auth_client(other_user)
        other.post(reverse("threads-like", args=[thread["id"]]))
        other.post(reverse("threads-comments", args=[thread["id"]]), {"content": "댓글"})
        assert reputation(user) == 11
        assert reputation(other_user) == 3

        auth_client.delete(reverse("threads-detail", args=[thread["id"]]))

        assert reputation(user) == 0
        assert reputation(other_user) == 0


# ---------------------------------------------------------------------------
# GET /users/{username}/threads/
# ---------------------------------------------------------------------------
class TestUserThreads:
    def test_lists_visible_threads_of_user(self, api_client):
        author = UserFactory(username="Writer")
        older = ThreadFactory(user=author)
        newer = ThreadFactory(user=author)
        ThreadFactory(user=author, is_hidden=True)
        ThreadFactory()
        set_created_at(older, timezone.now() - timedelta(hours=1))

        response = api_client.get(user_threads_url("writer"))

        assert response.status_code == 200
        assert ids(response) == [newer.pk, older.pk]
        assert set(response.json()["results"][0]) == THREAD_LIST_KEYS

    def test_unknown_user_is_404(self, api_client):
        response = api_client.get(user_threads_url("ghost"))
        assert response.status_code == 404

    def test_paginated(self, api_client):
        author = UserFactory()
        ThreadFactory.create_batch(3, user=author)
        body = api_client.get(user_threads_url(author.username), {"page_size": 2}).json()
        assert body["count"] == 3
        assert len(body["results"]) == 2
        assert body["next"] is not None
