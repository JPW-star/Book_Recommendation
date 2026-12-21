"""GET /users/ranking/, /users/<username>/, follow toggle and follower lists (spec §4.3)."""

from datetime import timedelta

import pytest
from django.db.models.query import QuerySet
from django.urls import reverse
from django.utils import timezone

from accounts.models import Follow, User
from accounts.services import follow_user, unfollow_user
from conftest import make_auth_client
from core.exceptions import ApiError
from core.testing.factories import (
    BadgeFactory,
    FollowFactory,
    ShelfEntryFactory,
    ThreadFactory,
    UserBadgeFactory,
    UserFactory,
)
from gamification.models import Badge, UserBadge
from notifications.models import Notification

pytestmark = pytest.mark.django_db

PUBLIC_KEYS = {
    "id",
    "username",
    "bio",
    "rank",
    "reputation",
    "date_joined",
    "followers_count",
    "followings_count",
    "threads_count",
    "read_count",
    "is_following",
    "badges",
}
BADGE_KEYS = {"code", "name", "description", "icon", "acquired_at"}


def profile_url(username):
    return reverse("users-detail", args=[username])


def follow_url(username):
    return reverse("users-follow", args=[username])


def usernames(response):
    return [row["username"] for row in response.json()["results"]]


# ---------------------------------------------------------------------------
# GET /users/<username>/
# ---------------------------------------------------------------------------
class TestProfile:
    def test_public_shape_for_anonymous(self, api_client):
        target = UserFactory(bio="책 읽는 사람", reputation=120, rank="R2")
        ThreadFactory.create_batch(2, user=target)
        ThreadFactory(user=target, is_hidden=True)
        ShelfEntryFactory(user=target, status="READ")
        FollowFactory.create_batch(3, following=target)
        FollowFactory(follower=target)

        response = api_client.get(profile_url(target.username))

        assert response.status_code == 200
        body = response.json()
        assert set(body) == PUBLIC_KEYS
        assert body["id"] == target.pk
        assert body["bio"] == "책 읽는 사람"
        assert body["rank"] == "R2"
        assert body["reputation"] == 120
        assert body["followers_count"] == 3
        assert body["followings_count"] == 1
        assert body["threads_count"] == 2  # hidden thread excluded
        assert body["read_count"] == 1
        assert body["is_following"] is False

    def test_never_leaks_private_fields(self, api_client, auth_client):
        # regression: the old profile endpoint exposed email and the notification list
        target = UserFactory(email="secret@example.com", google_sub="google-123")
        Notification.objects.create(recipient=target, type=Notification.Type.LEVEL_UP)

        for client in (api_client, auth_client):
            body = client.get(profile_url(target.username)).json()
            assert set(body) == PUBLIC_KEYS
            for private in (
                "email",
                "notifications",
                "unread_notifications",
                "google_sub",
                "has_google",
                "password",
                "attendance_count",
                "is_staff",
                "favorite_categories",
            ):
                assert private not in body
            assert "secret@example.com" not in str(body)
            assert "google-123" not in str(body)

    def test_is_following_for_logged_in_viewer(self, auth_client, user):
        target = UserFactory()
        assert auth_client.get(profile_url(target.username)).json()["is_following"] is False

        FollowFactory(follower=user, following=target)
        assert auth_client.get(profile_url(target.username)).json()["is_following"] is True

    def test_own_profile(self, auth_client, user):
        body = auth_client.get(profile_url(user.username)).json()
        assert body["id"] == user.pk
        assert body["is_following"] is False

    def test_badges_list_every_badge_with_acquired_at_or_null(self, api_client):
        target = UserFactory()
        UserBadgeFactory(user=target, badge=Badge.objects.get(code="FIRST_THREAD"))
        UserBadgeFactory(user=target, badge=Badge.objects.get(code="FOLLOWER_10"))
        UserBadgeFactory(badge=Badge.objects.get(code="THREAD_5"))  # someone else's

        badges = api_client.get(profile_url(target.username)).json()["badges"]

        expected_order = list(
            Badge.objects.order_by("threshold", "code").values_list("code", flat=True)
        )
        assert [b["code"] for b in badges] == expected_order
        assert all(set(b) == BADGE_KEYS for b in badges)
        earned = {b["code"] for b in badges if b["acquired_at"]}
        assert earned == {"FIRST_THREAD", "FOLLOWER_10"}
        first = next(b for b in badges if b["code"] == "FIRST_THREAD")
        seeded = Badge.objects.get(code="FIRST_THREAD")
        assert (first["name"], first["icon"], first["description"]) == (
            seeded.name,
            seeded.icon,
            seeded.description,
        )
        thread_5 = next(b for b in badges if b["code"] == "THREAD_5")
        assert thread_5["acquired_at"] is None

    def test_unknown_user_is_404(self, api_client):
        response = api_client.get(profile_url("nobody_here"))
        assert response.status_code == 404
        assert response.json()["code"] == "not_found"

    def test_inactive_user_is_404(self, api_client):
        target = UserFactory(is_active=False)
        assert api_client.get(profile_url(target.username)).status_code == 404

    def test_username_lookup_ignores_case(self, api_client):
        target = UserFactory(username="BookLover")
        response = api_client.get(profile_url("booklover"))
        assert response.status_code == 200
        assert response.json()["id"] == target.pk

    def test_exact_match_wins_over_case_insensitive_duplicates(self, api_client):
        # admin-created accounts can differ only by case; never 500 on MultipleObjectsReturned
        UserFactory(username="Twin", email="twin-upper@example.com")
        lower = UserFactory(username="twin", email="twin-lower@example.com")
        assert api_client.get(profile_url("twin")).json()["id"] == lower.pk
        assert api_client.get(profile_url("TWIN")).status_code == 200

    def test_inactive_followers_are_not_counted(self, api_client):
        target = UserFactory()
        FollowFactory(following=target)
        FollowFactory(following=target, follower=UserFactory(is_active=False))

        assert api_client.get(profile_url(target.username)).json()["followers_count"] == 1

    @pytest.mark.parametrize("n_badges", [1, 15])
    def test_query_count_is_constant(self, auth_client, n_badges, django_assert_max_num_queries):
        target = UserFactory()
        BadgeFactory.create_batch(10)
        for badge in Badge.objects.all()[:n_badges]:
            UserBadgeFactory(user=target, badge=badge)

        # auth user + profile row + user_badges prefetch + all badges
        with django_assert_max_num_queries(4):
            response = auth_client.get(profile_url(target.username))
        badges = response.json()["badges"]
        assert len(badges) == Badge.objects.count()
        assert sum(1 for b in badges if b["acquired_at"]) == n_badges


# ---------------------------------------------------------------------------
# GET /users/ranking/
# ---------------------------------------------------------------------------
class TestRanking:
    url = reverse("users-ranking")

    def test_orders_by_reputation_then_join_date(self, api_client):
        now = timezone.now()
        old = UserFactory(username="old_timer", reputation=50)
        new = UserFactory(username="newbie", reputation=50)
        User.objects.filter(pk=old.pk).update(date_joined=now - timedelta(days=10))
        User.objects.filter(pk=new.pk).update(date_joined=now)
        champion = UserFactory(username="champion", reputation=900, rank="R4")
        UserFactory(username="zero", reputation=0)
        UserFactory(username="banned", reputation=5000, is_active=False)

        response = api_client.get(self.url)

        assert response.status_code == 200
        body = response.json()
        assert set(body) == {"count", "next", "previous", "results"}
        assert body["count"] == 4  # inactive excluded
        assert usernames(response) == ["champion", "old_timer", "newbie", "zero"]
        assert body["results"][0] == {
            "id": champion.pk,
            "username": "champion",
            "rank": "R4",
            "reputation": 900,
            "is_following": False,
        }

    def test_staff_and_superusers_are_not_ranked(self, api_client):
        UserFactory(username="reader", reputation=3)
        UserFactory(username="operator", reputation=0, is_staff=True)
        UserFactory(username="boss", reputation=999, is_staff=True, is_superuser=True)
        UserFactory(username="root_only", reputation=500, is_superuser=True)

        response = api_client.get(self.url)

        assert response.json()["count"] == 1
        assert usernames(response) == ["reader"]

    def test_is_following_for_logged_in_viewer(self, auth_client, user):
        followed = UserFactory(reputation=10)
        UserFactory(reputation=5)
        FollowFactory(follower=user, following=followed)

        rows = {r["username"]: r for r in auth_client.get(self.url).json()["results"]}

        assert rows[followed.username]["is_following"] is True
        assert sum(r["is_following"] for r in rows.values()) == 1

    def test_paginated(self, api_client):
        UserFactory.create_batch(5)
        body = api_client.get(self.url, {"page_size": 2}).json()
        assert body["count"] == 5
        assert len(body["results"]) == 2
        assert body["next"]

    @pytest.mark.parametrize("n_users", [3, 15])
    def test_query_count_is_constant(
        self, auth_client, user, n_users, django_assert_max_num_queries
    ):
        for i, other in enumerate(UserFactory.create_batch(n_users)):
            if i % 2:
                FollowFactory(follower=user, following=other)

        # auth user + count + page
        with django_assert_max_num_queries(3):
            response = auth_client.get(self.url)
        assert response.json()["count"] == n_users + 1


# ---------------------------------------------------------------------------
# POST / DELETE /users/<username>/follow/
# ---------------------------------------------------------------------------
class TestFollow:
    def test_follow_creates_relation_and_notifies(self, auth_client, user):
        target = UserFactory()

        response = auth_client.post(follow_url(target.username))

        assert response.status_code == 200
        assert response.json() == {"following": True, "followers_count": 1}
        assert Follow.objects.filter(follower=user, following=target).exists()
        note = Notification.objects.get(recipient=target)
        assert note.type == Notification.Type.FOLLOW
        assert note.actor == user

    def test_follow_is_idempotent(self, auth_client, user):
        target = UserFactory()
        FollowFactory(following=target)

        first = auth_client.post(follow_url(target.username))
        second = auth_client.post(follow_url(target.username))

        assert first.json() == second.json() == {"following": True, "followers_count": 2}
        assert Follow.objects.filter(follower=user, following=target).count() == 1
        assert Notification.objects.filter(recipient=target, actor=user).count() == 1

    def test_refollow_dedupes_unread_notification(self, auth_client):
        target = UserFactory()
        url = follow_url(target.username)

        auth_client.post(url)
        auth_client.delete(url)
        auth_client.post(url)  # the unread FOLLOW from the same actor is reused
        assert Notification.objects.filter(recipient=target).count() == 1

        Notification.objects.update(is_read=True)
        auth_client.delete(url)
        auth_client.post(url)
        assert Notification.objects.filter(recipient=target).count() == 2

    def test_unfollow(self, auth_client, user):
        target = UserFactory()
        FollowFactory(follower=user, following=target)

        response = auth_client.delete(follow_url(target.username))

        assert response.status_code == 200
        assert response.json() == {"following": False, "followers_count": 0}
        assert not Follow.objects.filter(follower=user, following=target).exists()
        assert not Notification.objects.exists()  # unfollow never notifies

    def test_unfollow_is_idempotent(self, auth_client):
        target = UserFactory()
        response = auth_client.delete(follow_url(target.username))
        assert response.status_code == 200
        assert response.json() == {"following": False, "followers_count": 0}

    @pytest.mark.parametrize("method", ["post", "delete"])
    def test_self_follow_is_400(self, auth_client, user, method):
        response = getattr(auth_client, method)(follow_url(user.username))

        assert response.status_code == 400
        assert response.json()["code"] == "cannot_follow_self"
        assert not Follow.objects.exists()

    @pytest.mark.parametrize("method", ["post", "delete"])
    def test_requires_auth(self, api_client, method):
        target = UserFactory()
        response = getattr(api_client, method)(follow_url(target.username))
        assert response.status_code == 401
        assert response.json()["code"] == "not_authenticated"

    @pytest.mark.parametrize("method", ["post", "delete"])
    def test_unknown_or_inactive_target_is_404(self, auth_client, method):
        inactive = UserFactory(is_active=False)
        for name in ("ghost_user", inactive.username):
            response = getattr(auth_client, method)(follow_url(name))
            assert response.status_code == 404
            assert response.json()["code"] == "not_found"

    def test_tenth_follower_earns_badge(self, auth_client):
        target = UserFactory()
        FollowFactory.create_batch(9, following=target)

        auth_client.post(follow_url(target.username))

        assert UserBadge.objects.filter(user=target, badge__code="FOLLOWER_10").exists()
        assert Notification.objects.filter(
            recipient=target, type=Notification.Type.BADGE_ACQUIRED
        ).exists()


class TestFollowService:
    def test_existing_follow_is_not_recreated_or_renotified(self):
        follower, target = UserFactory(), UserFactory()
        FollowFactory(follower=follower, following=target)

        assert follow_user(follower, target) is False
        assert not Notification.objects.exists()

    def test_race_on_create_returns_existing_row(self, monkeypatch):
        """Double click: the other request inserts the row between our get() and create()."""
        follower, target = UserFactory(), UserFactory()
        FollowFactory(follower=follower, following=target)  # the other request's row
        real_get = QuerySet.get
        stale = {"pending": True}

        def stale_get(self, *args, **kwargs):
            if self.model is Follow and stale["pending"]:
                stale["pending"] = False
                raise Follow.DoesNotExist  # our first read missed the concurrent insert
            return real_get(self, *args, **kwargs)

        monkeypatch.setattr(QuerySet, "get", stale_get)

        assert follow_user(follower, target) is False  # IntegrityError handled, no 500
        assert not stale["pending"]
        assert Follow.objects.filter(follower=follower, following=target).count() == 1
        assert not Notification.objects.exists()

    def test_self_follow_raises(self):
        user = UserFactory()
        with pytest.raises(ApiError):
            follow_user(user, user)
        with pytest.raises(ApiError):
            unfollow_user(user, user)

    def test_unfollow_reports_whether_deleted(self):
        follow = FollowFactory()
        assert unfollow_user(follow.follower, follow.following) is True
        assert unfollow_user(follow.follower, follow.following) is False


# ---------------------------------------------------------------------------
# GET /users/<username>/followers/ , /followings/
# ---------------------------------------------------------------------------
def _age_follows(*follows):
    """Give follows strictly increasing created_at in the given order."""
    base = timezone.now() - timedelta(days=1)
    for i, follow in enumerate(follows):
        Follow.objects.filter(pk=follow.pk).update(created_at=base + timedelta(minutes=i))


class TestFollowLists:
    def test_followers_newest_first_with_viewer_is_following(self, auth_client, user):
        target = UserFactory()
        a = UserFactory(username="aa_fan")
        b = UserFactory(username="bb_fan")
        c = UserFactory(username="cc_fan")
        _age_follows(
            FollowFactory(follower=a, following=target),
            FollowFactory(follower=b, following=target),
            FollowFactory(follower=c, following=target),
        )
        FollowFactory(follower=user, following=b)  # the viewer follows b
        FollowFactory(follower=a, following=UserFactory())  # unrelated

        response = auth_client.get(reverse("users-followers", args=[target.username]))

        assert response.status_code == 200
        body = response.json()
        assert body["count"] == 3
        assert usernames(response) == ["cc_fan", "bb_fan", "aa_fan"]
        assert body["results"][1] == {
            "id": b.pk,
            "username": "bb_fan",
            "rank": "R1",
            "is_following": True,
        }
        assert body["results"][0]["is_following"] is False

    def test_followings_newest_first(self, api_client):
        target = UserFactory()
        x, y = UserFactory(username="xx_star"), UserFactory(username="yy_star")
        _age_follows(
            FollowFactory(follower=target, following=y),
            FollowFactory(follower=target, following=x),
        )
        FollowFactory(follower=x, following=target)  # reverse direction is not a following

        response = api_client.get(reverse("users-followings", args=[target.username]))

        assert response.status_code == 200
        assert usernames(response) == ["xx_star", "yy_star"]
        assert all(row["is_following"] is False for row in response.json()["results"])

    @pytest.mark.parametrize("name", ["users-followers", "users-followings"])
    def test_inactive_users_are_hidden(self, api_client, name):
        target = UserFactory()
        ghost = UserFactory(is_active=False)
        FollowFactory(follower=ghost, following=target)
        FollowFactory(follower=target, following=ghost)

        body = api_client.get(reverse(name, args=[target.username])).json()
        assert body["count"] == 0

    @pytest.mark.parametrize("name", ["users-followers", "users-followings"])
    def test_unknown_user_is_404(self, api_client, name):
        response = api_client.get(reverse(name, args=["nobody_here"]))
        assert response.status_code == 404
        assert response.json()["code"] == "not_found"

    @pytest.mark.parametrize("name", ["users-followers", "users-followings"])
    @pytest.mark.parametrize("n_users", [3, 15])
    def test_query_count_is_constant(
        self, auth_client, user, name, n_users, django_assert_max_num_queries
    ):
        target = UserFactory()
        for i, other in enumerate(UserFactory.create_batch(n_users)):
            FollowFactory(follower=other, following=target)
            FollowFactory(follower=target, following=other)
            if i % 2:
                FollowFactory(follower=user, following=other)

        # auth user + target lookup + count + page
        with django_assert_max_num_queries(4):
            response = auth_client.get(reverse(name, args=[target.username]))
        assert response.json()["count"] == n_users

    def test_follow_shows_up_in_both_lists(self, user):
        client = make_auth_client(user)
        target = UserFactory()
        client.post(follow_url(target.username))

        followers = client.get(reverse("users-followers", args=[target.username])).json()
        followings = client.get(reverse("users-followings", args=[user.username])).json()

        assert [r["id"] for r in followers["results"]] == [user.pk]
        assert followers["results"][0]["is_following"] is False  # that row is the viewer
        assert [r["id"] for r in followings["results"]] == [target.pk]
        assert followings["results"][0]["is_following"] is True
