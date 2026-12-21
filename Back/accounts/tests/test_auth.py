import pytest
from django.conf import settings
from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import User
from accounts.tokens import issue_tokens
from core.testing.factories import DEFAULT_PASSWORD, GoogleUserFactory, UserFactory
from gamification.models import Attendance

pytestmark = pytest.mark.django_db

COOKIE = settings.AUTH_REFRESH_COOKIE_NAME
ME_KEYS = {
    "id",
    "username",
    "email",
    "bio",
    "rank",
    "reputation",
    "attendance_count",
    "date_joined",
    "is_staff",
    "followers_count",
    "followings_count",
    "favorite_categories",
    "unread_notifications",
    "has_google",
    "has_password",
}


def register(client, **overrides):
    payload = {
        "username": "reader_01",
        "email": "Reader@Example.com",
        "password1": "Str0ng-pass!",
        "password2": "Str0ng-pass!",
        **overrides,
    }
    return client.post(reverse("auth-register"), payload, format="json")


def login(client, username, password=DEFAULT_PASSWORD):
    return client.post(
        reverse("auth-login"), {"username": username, "password": password}, format="json"
    )


def assert_refresh_cookie(response):
    morsel = response.cookies[COOKIE]
    assert morsel.value
    assert morsel["httponly"] is True
    assert morsel["path"] == "/api/v1/auth/"
    assert morsel["samesite"] == "Lax"
    assert not morsel["secure"]  # Secure only in prod
    return morsel.value


def assert_cookie_cleared(response):
    morsel = response.cookies[COOKIE]
    assert morsel.value == ""
    assert morsel["path"] == "/api/v1/auth/"
    assert morsel["max-age"] == 0


# ---------------------------------------------------------------------------
# register
# ---------------------------------------------------------------------------
class TestRegister:
    def test_creates_user_and_signs_in(self, api_client):
        response = register(api_client)

        assert response.status_code == 201
        body = response.json()
        assert set(body) == {"access", "user"}
        assert set(body["user"]) == ME_KEYS
        assert body["user"]["username"] == "reader_01"
        assert body["user"]["has_password"] is True
        assert body["user"]["has_google"] is False
        assert "refresh" not in body  # refresh lives only in the cookie
        assert_refresh_cookie(response)

        user = User.objects.get(username="reader_01")
        assert user.email == "Reader@example.com"  # domain normalized by create_user
        assert user.check_password("Str0ng-pass!")
        assert user.password != "Str0ng-pass!"  # regression: never stored in plaintext
        assert Attendance.objects.filter(user=user).count() == 1

    @pytest.mark.parametrize(
        ("overrides", "field"),
        [
            ({"username": "ab"}, "username"),
            ({"username": "has space"}, "username"),
            ({"username": "한글아이디"}, "username"),
            ({"username": "x" * 21}, "username"),
            ({"username": "ranking"}, "username"),
            ({"email": "not-an-email"}, "email"),
            ({"password2": "different-pass!"}, "password2"),
            ({"password1": "1234", "password2": "1234"}, "password1"),
        ],
    )
    def test_validation_errors(self, api_client, overrides, field):
        response = register(api_client, **overrides)

        assert response.status_code == 400
        body = response.json()
        assert body["code"] == "validation_error"
        assert field in body["details"]

    def test_duplicate_username_and_email_are_case_insensitive(self, api_client):
        UserFactory(username="Reader_01", email="reader@example.com")

        response = register(api_client)

        assert response.status_code == 400
        assert set(response.json()["details"]) >= {"username", "email"}


# ---------------------------------------------------------------------------
# login
# ---------------------------------------------------------------------------
class TestLogin:
    def test_success_returns_access_user_and_cookie(self, api_client, user):
        response = login(api_client, user.username)

        assert response.status_code == 200
        body = response.json()
        assert set(body) == {"access", "user"}
        assert body["user"]["id"] == user.pk
        assert body["user"]["attendance_count"] == 1
        assert_refresh_cookie(response)
        user.refresh_from_db()
        assert user.last_login is not None

    def test_username_is_case_insensitive(self, api_client):
        UserFactory(username="CamelCase")
        assert login(api_client, "camelcase").status_code == 200

    @pytest.mark.parametrize("password", ["wrong-password", ""])
    def test_bad_credentials(self, api_client, user, password):
        response = login(api_client, user.username, password)

        assert response.status_code in (400, 401)
        if response.status_code == 401:
            assert response.json()["code"] == "invalid_credentials"
        assert COOKIE not in response.cookies

    def test_wrong_password_is_401_invalid_credentials(self, api_client, user):
        response = login(api_client, user.username, "nope-nope")

        assert response.status_code == 401
        assert response.json() == {
            "code": "invalid_credentials",
            "message": "아이디 또는 비밀번호가 올바르지 않습니다.",
            "details": None,
        }

    def test_inactive_user_cannot_login(self, api_client):
        inactive = UserFactory(is_active=False)
        assert login(api_client, inactive.username).status_code == 401

    def test_expired_or_garbage_bearer_header_does_not_block_login(self, api_client, user):
        api_client.credentials(HTTP_AUTHORIZATION="Bearer not-a-real-token")
        assert login(api_client, user.username).status_code == 200

    def test_attendance_counts_once_per_day(self, api_client, user):
        login(api_client, user.username)
        login(api_client, user.username)
        user.refresh_from_db()
        assert user.attendance_count == 1
        assert user.reputation == 5


# ---------------------------------------------------------------------------
# refresh / logout
# ---------------------------------------------------------------------------
class TestRefreshAndLogout:
    def _signed_in_client(self, user) -> tuple[APIClient, str]:
        client = APIClient()
        response = login(client, user.username)
        return client, response.cookies[COOKIE].value

    def test_refresh_rotates_cookie_and_returns_access(self, user):
        client, first = self._signed_in_client(user)

        response = client.post(reverse("auth-token-refresh"))

        assert response.status_code == 200
        assert set(response.json()) == {"access"}
        second = assert_refresh_cookie(response)
        assert second != first

        # the old refresh token is blacklisted after rotation; once its grace window is over
        # a replay is 401 but leaves the cookie alone (the browser may hold a newer one)
        cache.clear()
        client.cookies[COOKIE] = first
        replay = client.post(reverse("auth-token-refresh"))
        assert replay.status_code == 401
        assert replay.json()["code"] == "token_not_valid"
        assert COOKIE not in replay.cookies

    def test_new_access_token_authenticates(self, user):
        client, _ = self._signed_in_client(user)
        access = client.post(reverse("auth-token-refresh")).json()["access"]

        fresh = APIClient()
        fresh.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        assert fresh.get(reverse("users-me")).status_code == 200

    def test_refresh_without_cookie_is_401(self, api_client):
        response = api_client.post(reverse("auth-token-refresh"))

        assert response.status_code == 401
        assert response.json()["code"] == "token_not_valid"
        assert_cookie_cleared(response)

    def test_refresh_with_garbage_cookie_is_401(self, api_client):
        api_client.cookies[COOKIE] = "garbage"
        response = api_client.post(reverse("auth-token-refresh"))
        assert response.status_code == 401
        assert_cookie_cleared(response)

    def test_refresh_for_deleted_user_is_401(self, user):
        client, _ = self._signed_in_client(user)
        user.delete()
        assert client.post(reverse("auth-token-refresh")).status_code == 401

    def test_logout_blacklists_refresh_and_clears_cookie(self, user):
        client, refresh = self._signed_in_client(user)

        response = client.post(reverse("auth-logout"))

        assert response.status_code == 204
        assert_cookie_cleared(response)
        client.cookies[COOKIE] = refresh
        assert client.post(reverse("auth-token-refresh")).status_code == 401

    def test_logout_without_cookie_is_still_204(self, api_client):
        response = api_client.post(reverse("auth-logout"))
        assert response.status_code == 204


# ---------------------------------------------------------------------------
# password change
# ---------------------------------------------------------------------------
class TestPasswordChange:
    url = "auth-password-change"

    def test_changes_password_and_logs_out_other_sessions(self, auth_client, user):
        other_session = issue_tokens(user).refresh

        response = auth_client.post(
            reverse(self.url),
            {
                "old_password": DEFAULT_PASSWORD,
                "new_password1": "N3w-secret-pass",
                "new_password2": "N3w-secret-pass",
            },
            format="json",
        )

        assert response.status_code == 204
        current = assert_refresh_cookie(response)  # this session keeps working
        user.refresh_from_db()
        assert user.check_password("N3w-secret-pass")

        client = APIClient()
        client.cookies[COOKIE] = other_session
        assert client.post(reverse("auth-token-refresh")).status_code == 401
        client.cookies[COOKIE] = current
        assert client.post(reverse("auth-token-refresh")).status_code == 200

    def test_wrong_old_password(self, auth_client):
        response = auth_client.post(
            reverse(self.url),
            {
                "old_password": "wrong",
                "new_password1": "N3w-secret-pass",
                "new_password2": "N3w-secret-pass",
            },
            format="json",
        )
        assert response.status_code == 400
        assert "old_password" in response.json()["details"]

    def test_validators_apply(self, auth_client):
        response = auth_client.post(
            reverse(self.url),
            {"old_password": DEFAULT_PASSWORD, "new_password1": "123", "new_password2": "123"},
            format="json",
        )
        assert response.status_code == 400
        assert "new_password1" in response.json()["details"]

    def test_google_only_account_can_set_first_password(self):
        from conftest import make_auth_client

        google_user = GoogleUserFactory()
        client = make_auth_client(google_user)
        response = client.post(
            reverse(self.url),
            {"new_password1": "N3w-secret-pass", "new_password2": "N3w-secret-pass"},
            format="json",
        )
        assert response.status_code == 204
        google_user.refresh_from_db()
        assert google_user.check_password("N3w-secret-pass")

    def test_requires_authentication(self, api_client):
        response = api_client.post(reverse(self.url), {}, format="json")
        assert response.status_code == 401
        assert response.json()["code"] == "not_authenticated"
