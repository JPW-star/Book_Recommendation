"""GET /users/<username>/stats/?year=YYYY (spec §4.3)."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse
from django.utils import timezone

from core.testing.factories import (
    BookFactory,
    CategoryFactory,
    CommentFactory,
    ShelfEntryFactory,
    ThreadFactory,
    UserFactory,
)
from threads.models import Comment, Thread

pytestmark = pytest.mark.django_db

KST = ZoneInfo("Asia/Seoul")
UTC = ZoneInfo("UTC")
STATS_KEYS = {"year", "activity", "read_by_month", "genre_distribution", "shelf_counts"}
ALL_MONTHS = {str(m): 0 for m in range(1, 13)}


def stats_url(username):
    return reverse("users-stats", args=[username])


def thread_at(user, when, **kwargs):
    thread = ThreadFactory(user=user, **kwargs)
    Thread.objects.filter(pk=thread.pk).update(created_at=when)
    return thread


def comment_at(user, when, **kwargs):
    comment = CommentFactory(user=user, **kwargs)
    Comment.objects.filter(pk=comment.pk).update(created_at=when)
    return comment


class TestStats:
    def test_empty_user_has_every_bucket(self, api_client):
        target = UserFactory()

        response = api_client.get(stats_url(target.username), {"year": 2025})

        assert response.status_code == 200
        assert response.json() == {
            "year": 2025,
            "activity": {},
            "read_by_month": ALL_MONTHS,
            "genre_distribution": [],
            "shelf_counts": {"WISH": 0, "READING": 0, "READ": 0},
        }

    def test_default_year_is_current_kst_year(self, api_client):
        target = UserFactory()
        body = api_client.get(stats_url(target.username)).json()
        assert set(body) == STATS_KEYS
        assert body["year"] == timezone.localdate().year

    def test_activity_counts_visible_threads_and_comments_per_day(self, api_client):
        target = UserFactory()
        day = datetime(2025, 3, 10, 12, 0, tzinfo=KST)
        thread_at(target, day)
        thread_at(target, day.replace(hour=20))
        thread_at(target, day, is_hidden=True)  # moderated: not counted
        comment_at(target, day.replace(day=11))
        comment_at(target, day.replace(day=11), is_hidden=True)  # not counted
        comment_at(target, day.replace(day=11), thread=ThreadFactory(is_hidden=True))  # hidden
        thread_at(UserFactory(), day)  # someone else
        thread_at(target, datetime(2024, 3, 10, 12, tzinfo=KST))  # other year

        body = api_client.get(stats_url(target.username), {"year": 2025}).json()

        assert body["activity"] == {"2025-03-10": 2, "2025-03-11": 1}

    def test_activity_uses_kst_calendar_days(self, api_client):
        target = UserFactory()
        # 2025-12-31 23:30 KST == 14:30 UTC (same date either way)
        thread_at(target, datetime(2025, 12, 31, 23, 30, tzinfo=KST))
        # 2026-01-01 00:30 KST == 2025-12-31 15:30 UTC: UTC would file it under 2025-12-31
        thread_at(target, datetime(2025, 12, 31, 15, 30, tzinfo=UTC))
        # 2025-01-01 00:10 KST == 2024-12-31 15:10 UTC: belongs to 2025 in KST
        comment_at(target, datetime(2024, 12, 31, 15, 10, tzinfo=UTC))

        y2025 = api_client.get(stats_url(target.username), {"year": 2025}).json()
        y2026 = api_client.get(stats_url(target.username), {"year": 2026}).json()
        y2024 = api_client.get(stats_url(target.username), {"year": 2024}).json()

        assert y2025["activity"] == {"2025-01-01": 1, "2025-12-31": 1}
        assert y2026["activity"] == {"2026-01-01": 1}
        assert y2024["activity"] == {}

    def test_read_by_month_uses_finished_at_in_year(self, api_client):
        target = UserFactory()
        ShelfEntryFactory(user=target, status="READ", finished_at=date(2025, 1, 5))
        ShelfEntryFactory(user=target, status="READ", finished_at=date(2025, 1, 31))
        ShelfEntryFactory(user=target, status="READ", finished_at=date(2025, 12, 31))
        ShelfEntryFactory(user=target, status="READ", finished_at=date(2024, 6, 1))
        ShelfEntryFactory(user=target, status="READ", finished_at=None)
        ShelfEntryFactory(user=target, status="READING", finished_at=date(2025, 2, 1))

        body = api_client.get(stats_url(target.username), {"year": 2025}).json()

        assert body["read_by_month"] == {**ALL_MONTHS, "1": 2, "12": 1}

    def test_genre_distribution_and_shelf_counts(self, api_client):
        target = UserFactory()
        novel = CategoryFactory(name="소설", order=1)
        essay = CategoryFactory(name="에세이", order=2)
        science = CategoryFactory(name="과학", order=3)
        for _ in range(3):
            ShelfEntryFactory(user=target, status="READ", book=BookFactory(category=essay))
        ShelfEntryFactory(user=target, status="READ", book=BookFactory(category=novel))
        ShelfEntryFactory(
            user=target,
            status="READ",
            book=BookFactory(category=science),
            finished_at=date(2019, 1, 1),  # genre distribution is all-time
        )
        ShelfEntryFactory(user=target, status="WISH", book=BookFactory(category=novel))
        ShelfEntryFactory(user=target, status="READING", book=BookFactory(category=novel))
        ShelfEntryFactory(user=target, status="WISH")
        ShelfEntryFactory(status="READ", book=BookFactory(category=novel))  # someone else

        body = api_client.get(stats_url(target.username), {"year": 2025}).json()

        assert body["genre_distribution"] == [
            {"category": {"id": essay.pk, "name": "에세이"}, "count": 3},
            {"category": {"id": novel.pk, "name": "소설"}, "count": 1},  # ties: category order
            {"category": {"id": science.pk, "name": "과학"}, "count": 1},
        ]
        assert body["shelf_counts"] == {"WISH": 2, "READING": 1, "READ": 5}

    @pytest.mark.parametrize("year", ["abc", "1899", "-1", "2025.5"])
    def test_invalid_year_is_400(self, api_client, year):
        target = UserFactory()
        response = api_client.get(stats_url(target.username), {"year": year})
        assert response.status_code == 400
        body = response.json()
        assert body["code"] == "validation_error"
        assert "year" in body["details"]

    def test_future_year_is_400(self, api_client):
        target = UserFactory()
        next_year = timezone.localdate().year + 1
        response = api_client.get(stats_url(target.username), {"year": next_year})
        assert response.status_code == 400
        assert "year" in response.json()["details"]

    def test_unknown_or_inactive_user_is_404(self, api_client):
        inactive = UserFactory(is_active=False)
        for name in ("nobody_here", inactive.username):
            response = api_client.get(stats_url(name))
            assert response.status_code == 404
            assert response.json()["code"] == "not_found"

    @pytest.mark.parametrize("n_items", [3, 15])
    def test_query_count_is_constant(self, auth_client, n_items, django_assert_max_num_queries):
        target = UserFactory()
        for i in range(n_items):
            when = datetime(2025, 1 + i % 12, 1 + i, 12, tzinfo=KST)
            thread_at(target, when)
            comment_at(target, when)
            ShelfEntryFactory(user=target, status="READ", finished_at=when.date())
            ShelfEntryFactory(user=target, status="WISH")

        # auth user + target + threads/day + comments/day + months + genres + statuses
        with django_assert_max_num_queries(7):
            response = auth_client.get(stats_url(target.username), {"year": 2025})
        assert response.json()["shelf_counts"]["READ"] == n_items
