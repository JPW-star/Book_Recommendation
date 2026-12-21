import pytest
from django.db import IntegrityError, transaction

from accounts.models import Follow, User
from accounts.selectors import public_profile_queryset
from accounts.serializers import UserMiniSerializer, UserPublicSerializer
from core.testing.factories import (
    BadgeFactory,
    FollowFactory,
    ShelfEntryFactory,
    ThreadFactory,
    UserBadgeFactory,
    UserFactory,
)
from gamification.models import Badge

pytestmark = pytest.mark.django_db


class TestUserModel:
    def test_email_unique_ignoring_case(self):
        UserFactory(email="dup@example.com")
        with pytest.raises(IntegrityError), transaction.atomic():
            UserFactory(email="DUP@example.com")

    def test_blank_emails_do_not_collide(self):
        UserFactory(email="")
        UserFactory(email="")
        assert User.objects.filter(email="").count() == 2

    def test_defaults(self):
        user = UserFactory()
        assert user.rank == User.Rank.R1
        assert user.reputation == 0
        assert user.attendance_count == 0
        assert str(user) == user.username
        assert User.Rank.R5.label == "꽃"


class TestFollowModel:
    def test_cannot_follow_self(self):
        user = UserFactory()
        with pytest.raises(IntegrityError), transaction.atomic():
            Follow.objects.create(follower=user, following=user)

    def test_unique_pair(self):
        follow = FollowFactory()
        with pytest.raises(IntegrityError), transaction.atomic():
            Follow.objects.create(follower=follow.follower, following=follow.following)


class TestPublicSerializer:
    def test_shape_never_exposes_private_fields(self):
        # regression: the old public profile leaked email and notifications
        user = UserFactory(bio="안녕하세요")
        data = UserPublicSerializer(public_profile_queryset().get(pk=user.pk)).data
        assert set(data) == {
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
        assert "email" not in data

    def test_counts_and_badges(self):
        user = UserFactory()
        viewer = UserFactory()
        FollowFactory(follower=viewer, following=user)
        ThreadFactory.create_batch(2, user=user)
        ThreadFactory(user=user, is_hidden=True)
        ShelfEntryFactory(user=user, status="READ")
        ShelfEntryFactory(user=user, status="WISH")
        badge = BadgeFactory(code="TEST_PUBLIC", name="공개 배지", icon="*")
        UserBadgeFactory(user=user, badge=badge)

        data = UserPublicSerializer(public_profile_queryset(viewer).get(pk=user.pk)).data

        assert data["followers_count"] == 1
        assert data["followings_count"] == 0
        assert data["threads_count"] == 2  # hidden threads excluded
        assert data["read_count"] == 1
        assert data["is_following"] is True
        # every badge is listed; only earned ones carry acquired_at
        badges = {b["code"]: b for b in data["badges"]}
        assert len(badges) == Badge.objects.count()
        assert badges["TEST_PUBLIC"]["acquired_at"]
        assert [code for code, b in badges.items() if b["acquired_at"]] == ["TEST_PUBLIC"]

    def test_anonymous_viewer_is_not_following(self):
        user = UserFactory()
        data = UserPublicSerializer(public_profile_queryset(None).get(pk=user.pk)).data
        assert data["is_following"] is False

    def test_user_mini(self):
        user = UserFactory()
        assert UserMiniSerializer(user).data == {
            "id": user.pk,
            "username": user.username,
            "rank": "R1",
        }
