from datetime import datetime
from unittest import mock
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse

from accounts.models import User
from conftest import make_auth_client
from core.testing.factories import (
    DEFAULT_PASSWORD,
    BookFactory,
    CategoryFactory,
    FollowFactory,
    GoogleUserFactory,
    NotificationFactory,
    UserFactory,
)
from gamification.models import Attendance

pytestmark = pytest.mark.django_db

ME = "users-me"


class TestGetMe:
    def test_requires_auth(self, api_client):
        response = api_client.get(reverse(ME))
        assert response.status_code == 401
        assert response.json()["code"] == "not_authenticated"

    def test_invalid_token_is_401(self, api_client):
        api_client.credentials(HTTP_AUTHORIZATION="Bearer broken")
        response = api_client.get(reverse(ME))
        assert response.status_code == 401
        assert response.json()["code"] == "token_not_valid"

    def test_returns_me_shape_with_counts(self, auth_client, user):
        category = CategoryFactory()
        BookFactory.create_batch(2, category=category)
        user.favorite_categories.add(category)
        FollowFactory.create_batch(2, following=user)
        FollowFactory(follower=user)
        NotificationFactory.create_batch(3, recipient=user)
        NotificationFactory(recipient=user, is_read=True)

        response = auth_client.get(reverse(ME))

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == user.pk
        assert body["email"] == user.email
        assert body["followers_count"] == 2
        assert body["followings_count"] == 1
        assert body["unread_notifications"] == 3
        assert body["favorite_categories"] == [
            {"id": category.pk, "name": category.name, "slug": category.slug, "book_count": 2}
        ]
        assert body["has_password"] is True
        assert body["has_google"] is False
        assert "password" not in body

    def test_records_attendance_once_per_kst_day(self, auth_client, user):
        auth_client.get(reverse(ME))
        response = auth_client.get(reverse(ME))

        assert response.json()["attendance_count"] == 1
        assert response.json()["reputation"] == 5
        assert Attendance.objects.filter(user=user).count() == 1

    def test_attendance_uses_kst_date(self, auth_client, user):
        # 2024-01-01 15:30 UTC == 2024-01-02 00:30 KST (regression: old code used the UTC date)
        utc_now = datetime(2024, 1, 1, 15, 30, tzinfo=ZoneInfo("UTC"))
        with mock.patch("django.utils.timezone.now", return_value=utc_now):
            auth_client.get(reverse(ME))
        assert Attendance.objects.get(user=user).date.isoformat() == "2024-01-02"

    def test_query_count_is_bounded(self, auth_client, user, django_assert_max_num_queries):
        auth_client.get(reverse(ME))  # first call writes attendance
        with django_assert_max_num_queries(6):
            auth_client.get(reverse(ME))


class TestPatchMe:
    def test_updates_email_bio_and_favorites(self, auth_client, user):
        categories = CategoryFactory.create_batch(2)

        response = auth_client.patch(
            reverse(ME),
            {
                "email": "  new@example.com ",
                "bio": "책 좋아해요",
                "favorite_category_ids": [c.pk for c in categories],
            },
            format="json",
        )

        assert response.status_code == 200
        body = response.json()
        assert body["email"] == "new@example.com"
        assert body["bio"] == "책 좋아해요"
        assert {c["id"] for c in body["favorite_categories"]} == {c.pk for c in categories}

    def test_username_cannot_change(self, auth_client, user):
        response = auth_client.patch(reverse(ME), {"username": "hacker"}, format="json")
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.username != "hacker"

    def test_password_is_not_writable_here(self, auth_client, user):
        # regression: the old PUT /accounts/update/ stored the raw password
        response = auth_client.patch(reverse(ME), {"password": "plain-text-1"}, format="json")

        assert response.status_code == 200
        user.refresh_from_db()
        assert user.password != "plain-text-1"
        assert user.check_password(DEFAULT_PASSWORD)

    def test_email_must_be_unique_case_insensitive(self, auth_client):
        UserFactory(email="taken@example.com")
        response = auth_client.patch(reverse(ME), {"email": "TAKEN@example.com"}, format="json")
        assert response.status_code == 400
        assert "email" in response.json()["details"]

    def test_unknown_category_is_rejected(self, auth_client):
        response = auth_client.patch(reverse(ME), {"favorite_category_ids": [999]}, format="json")
        assert response.status_code == 400
        assert "favorite_category_ids" in response.json()["details"]

    def test_bio_length_limit(self, auth_client):
        response = auth_client.patch(reverse(ME), {"bio": "x" * 301}, format="json")
        assert response.status_code == 400


class TestDeleteMe:
    def test_deletes_with_correct_password(self, auth_client, user):
        response = auth_client.delete(reverse(ME), {"password": DEFAULT_PASSWORD}, format="json")

        assert response.status_code == 204
        assert not User.objects.filter(pk=user.pk).exists()
        assert response.cookies["refresh_token"].value == ""

    def test_wrong_password_keeps_account(self, auth_client, user):
        response = auth_client.delete(reverse(ME), {"password": "wrong"}, format="json")

        assert response.status_code == 400
        assert "password" in response.json()["details"]
        assert User.objects.filter(pk=user.pk).exists()

    def test_google_only_account_needs_confirm_phrase(self):
        google_user = GoogleUserFactory()
        client = make_auth_client(google_user)

        assert client.delete(reverse(ME), {"confirm": "네"}, format="json").status_code == 400
        assert client.delete(reverse(ME), {"confirm": "탈퇴"}, format="json").status_code == 204
        assert not User.objects.filter(pk=google_user.pk).exists()
