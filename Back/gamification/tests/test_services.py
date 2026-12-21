import json
from datetime import datetime, timedelta
from unittest import mock
from zoneinfo import ZoneInfo

import pytest
from django.db.models.signals import post_delete, post_save

from accounts.models import Follow, User
from books.models import ShelfEntry
from core.testing.factories import (
    BookFactory,
    CommentFactory,
    FollowFactory,
    ShelfEntryFactory,
    ThreadFactory,
    ThreadLikeFactory,
    UserFactory,
)
from gamification import services
from gamification.models import Attendance, Badge, ReputationEvent, UserBadge
from notifications.models import Notification
from threads.models import Comment, Thread, ThreadLike

pytestmark = pytest.mark.django_db
Kind = ReputationEvent.Kind


def reload(user):
    user.refresh_from_db()
    return user


def badge_codes(user):
    return set(UserBadge.objects.filter(user=user).values_list("badge__code", flat=True))


def notifications(user, type_):
    return Notification.objects.filter(recipient=user, type=type_)


# ---------------------------------------------------------------------------
# ledger
# ---------------------------------------------------------------------------
class TestAwardRevoke:
    def test_award_is_idempotent_per_object(self):
        user = UserFactory()
        services.award(user, Kind.THREAD, 1, 10)
        services.award(user, Kind.THREAD, 1, 10)

        assert reload(user).reputation == 10
        assert ReputationEvent.objects.filter(user=user).count() == 1
        assert user.reputation == 10  # caller instance is synced

    def test_revoke_removes_event_and_points(self):
        user = UserFactory()
        services.award(user, Kind.COMMENT, 7, 3)
        services.revoke(user, Kind.COMMENT, 7)
        services.revoke(user, Kind.COMMENT, 7)  # no-op

        assert reload(user).reputation == 0
        assert not ReputationEvent.objects.filter(user=user).exists()

    def test_reputation_never_negative(self):
        user = UserFactory()
        services.award(user, Kind.COMMENT, 1, 3)
        User.objects.filter(pk=user.pk).update(reputation=1)  # drifted counter
        services.revoke(user, Kind.COMMENT, 1)
        assert reload(user).reputation == 0


class TestRank:
    @pytest.mark.parametrize(
        ("points", "rank"),
        [(0, "R1"), (49, "R1"), (50, "R2"), (199, "R2"), (200, "R3"), (500, "R4"), (1000, "R5")],
    )
    def test_thresholds(self, points, rank):
        assert services.rank_for(points) == rank

    def test_level_up_notification_and_rank_never_drops(self):
        user = UserFactory()
        services.award(user, Kind.THREAD, 1, 45)
        assert reload(user).rank == "R1"

        services.award(user, Kind.THREAD, 2, 10)
        assert reload(user).rank == "R2"
        level_ups = notifications(user, Notification.Type.LEVEL_UP)
        assert [n.payload for n in level_ups] == [{"rank": "R2"}]
        assert level_ups[0].actor is None

        services.revoke(user, Kind.THREAD, 2)
        assert reload(user).reputation == 45
        assert user.rank == "R2"  # rank never goes down

    def test_multi_level_jump_sends_one_notification(self):
        user = UserFactory()
        services.award(user, Kind.THREAD, 1, 600)
        assert reload(user).rank == "R4"
        assert notifications(user, Notification.Type.LEVEL_UP).count() == 1


# ---------------------------------------------------------------------------
# attendance
# ---------------------------------------------------------------------------
class TestAttendance:
    def test_first_call_of_the_day_awards(self):
        user = UserFactory()
        assert services.record_attendance(user) is True
        assert services.record_attendance(user) is False

        reload(user)
        assert user.attendance_count == 1
        assert user.reputation == 5

    def test_uses_korean_date_not_utc(self):
        # regression: old code used the UTC date, so 00:30 KST counted as "yesterday"
        user = UserFactory()
        late_utc = datetime(2024, 3, 1, 15, 30, tzinfo=ZoneInfo("UTC"))  # 2024-03-02 00:30 KST
        with mock.patch("django.utils.timezone.now", return_value=late_utc):
            services.record_attendance(user)
        assert Attendance.objects.get(user=user).date.isoformat() == "2024-03-02"

    def test_new_kst_day_counts_again_and_grants_badge(self):
        user = UserFactory()
        start = datetime(2024, 3, 1, 1, 0, tzinfo=ZoneInfo("Asia/Seoul"))
        for day in range(10):
            with mock.patch("django.utils.timezone.now", return_value=start + timedelta(days=day)):
                assert services.record_attendance(user) is True

        reload(user)
        assert user.attendance_count == 10
        assert user.reputation == 50
        assert user.rank == "R2"
        assert "ATTENDANCE_10" in badge_codes(user)


# ---------------------------------------------------------------------------
# hooks
# ---------------------------------------------------------------------------
class TestThreadHooks:
    def test_thread_created_awards_and_first_badge(self):
        thread = ThreadFactory()
        services.on_thread_created(thread)
        services.on_thread_created(thread)  # retried request: no double award

        author = reload(thread.user)
        assert author.reputation == 10
        assert "FIRST_THREAD" in badge_codes(author)
        badge_notes = notifications(author, Notification.Type.BADGE_ACQUIRED)
        assert badge_notes.get().payload["badge"] == "FIRST_THREAD"

    def test_thread_deleted_revokes_thread_likes_and_comments(self):
        thread = ThreadFactory()
        author = thread.user
        services.on_thread_created(thread)
        commenter = UserFactory()
        comment = CommentFactory(thread=thread, user=commenter)
        services.on_comment_created(comment)
        liker = UserFactory()
        ThreadLikeFactory(thread=thread, user=liker)
        services.on_thread_liked(thread, liker)
        assert reload(author).reputation == 11
        assert reload(commenter).reputation == 3

        services.on_thread_deleted(thread)
        thread.delete()

        assert reload(author).reputation == 0
        assert reload(commenter).reputation == 0
        assert not ReputationEvent.objects.exists()

    def test_delete_hook_requires_saved_instance(self):
        thread = ThreadFactory()
        thread.delete()
        with pytest.raises(ValueError, match=r"before \.delete\(\)"):
            services.on_thread_deleted(thread)

    def test_create_delete_cycle_cannot_farm_points(self):
        # regression: points used to be awarded on create and never revoked
        user = UserFactory()
        book = BookFactory()
        for _ in range(5):
            thread = Thread.objects.create(user=user, book=book, title="t", content="c")
            services.on_thread_created(thread)
            services.on_thread_deleted(thread)
            thread.delete()
        assert reload(user).reputation == 0


class TestCommentHooks:
    def test_comment_created_and_deleted(self):
        comment = CommentFactory()
        services.on_comment_created(comment)
        assert reload(comment.user).reputation == 3

        services.on_comment_deleted(comment)
        comment.delete()
        assert reload(comment.user).reputation == 0

    def test_comment_badge(self):
        user = UserFactory()
        thread = ThreadFactory()
        for _ in range(20):
            services.on_comment_created(
                Comment.objects.create(thread=thread, user=user, content="c")
            )
        assert "COMMENT_20" in badge_codes(user)


class TestLikeHooks:
    def test_like_awards_author_once_and_unlike_revokes(self):
        thread = ThreadFactory()
        liker = UserFactory()

        services.on_thread_liked(thread, liker)
        services.on_thread_liked(thread, liker)
        assert reload(thread.user).reputation == 1

        services.on_thread_unliked(thread, liker)
        assert reload(thread.user).reputation == 0

    def test_like_unlike_spam_cannot_farm(self):
        thread = ThreadFactory()
        liker = UserFactory()
        for _ in range(5):
            like = ThreadLike.objects.create(thread=thread, user=liker)
            services.on_thread_liked(thread, liker)
            like.delete()
            services.on_thread_unliked(thread, liker)
        services.on_thread_liked(thread, liker)
        assert reload(thread.user).reputation == 1

    def test_self_like_gives_nothing(self):
        thread = ThreadFactory()
        services.on_thread_liked(thread, thread.user)
        assert reload(thread.user).reputation == 0
        assert not ReputationEvent.objects.exists()

    def test_like_object_id_is_unique_per_pair(self):
        assert services.like_object_id(1, 2) != services.like_object_id(2, 1)
        assert services.like_object_id(12, 345) == 12 * 10**10 + 345


class TestBadges:
    def test_seeded_badges(self):
        assert set(Badge.objects.values_list("code", flat=True)) >= {
            "FIRST_THREAD",
            "THREAD_5",
            "ATTENDANCE_10",
            "READ_10",
            "REVIEWER_5",
            "FOLLOWER_10",
            "COMMENT_20",
        }
        assert Badge.objects.get(code="THREAD_5").threshold == 5

    def test_evaluate_returns_only_new_badges(self):
        user = UserFactory()
        ThreadFactory.create_batch(5, user=user)

        first = services.evaluate_badges(user)
        second = services.evaluate_badges(user)

        assert {b.code for b in first} == {"FIRST_THREAD", "THREAD_5"}
        assert second == []
        assert notifications(user, Notification.Type.BADGE_ACQUIRED).count() == 2

    def test_rules_filter(self):
        user = UserFactory()
        ThreadFactory(user=user)
        assert services.evaluate_badges(user, rules=[Badge.Rule.COMMENT_COUNT]) == []
        assert services.evaluate_badges(user, rules=[]) == []

    def test_on_follow_follower_badge(self):
        star = UserFactory()
        for _ in range(10):
            follow = FollowFactory(following=star)
            services.on_follow(follow.follower, star)
        assert Follow.objects.filter(following=star).count() == 10
        assert "FOLLOWER_10" in badge_codes(star)

    def test_on_shelf_changed_read_and_rating_badges(self):
        user = UserFactory()
        ShelfEntryFactory.create_batch(10, user=user, status=ShelfEntry.Status.READ, rating=4)
        services.on_shelf_changed(user)
        assert {"READ_10", "REVIEWER_5"} <= badge_codes(user)

    def test_badge_payload_has_name_for_messages(self):
        user = UserFactory()
        ThreadFactory(user=user)
        services.evaluate_badges(user)
        note = notifications(user, Notification.Type.BADGE_ACQUIRED).get()
        assert note.payload == {"badge": "FIRST_THREAD", "name": "첫 기록", "icon": "✍️"}


class TestNoSignals:
    """Regression: the old app awarded points from post_save signals (also on loaddata)."""

    @pytest.mark.parametrize("model", [User, Thread, Comment, ThreadLike, Follow, ShelfEntry])
    def test_no_domain_signal_receivers(self, model):
        assert not post_save.has_listeners(model)
        assert not post_delete.has_listeners(model)

    def test_creating_rows_directly_awards_nothing(self):
        thread = ThreadFactory()
        CommentFactory(thread=thread)
        ThreadLikeFactory(thread=thread)
        assert reload(thread.user).reputation == 0
        assert not ReputationEvent.objects.exists()
        assert not Notification.objects.exists()

    def test_loaddata_awards_nothing(self, tmp_path):
        from django.core.management import call_command

        user = UserFactory()
        book = BookFactory()
        fixture = tmp_path / "threads.json"
        record = {
            "model": "threads.thread",
            "pk": 900,
            "fields": {
                "user": user.pk,
                "book": book.pk,
                "title": "fixture",
                "content": "c",
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
            },
        }
        fixture.write_text(
            json.dumps([record]),
            encoding="utf-8",
        )
        call_command("loaddata", str(fixture), verbosity=0)

        assert Thread.objects.filter(pk=900).exists()
        assert reload(user).reputation == 0
