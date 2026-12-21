"""Login throttling (spoofed X-Forwarded-For, per-username failures), the refresh grace
window for concurrent refreshes, and GET /auth/config/ (spec §1.1, §4.2)."""

import pytest
from django.conf import settings
from django.core.cache import cache
from django.urls import reverse
from rest_framework.request import Request
from rest_framework.test import APIClient, APIRequestFactory
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

from accounts import tokens
from accounts.tokens import REFRESH_GRACE_SECONDS, issue_tokens, rotate_refresh
from core.testing.factories import DEFAULT_PASSWORD, UserFactory
from core.throttles import LoginFailureThrottle, LoginRateThrottle, RegisterRateThrottle

pytestmark = pytest.mark.django_db

COOKIE = settings.AUTH_REFRESH_COOKIE_NAME
LOGIN = reverse("auth-login")
REFRESH = reverse("auth-token-refresh")


def set_rate(monkeypatch, throttle_class, scope, rate):
    monkeypatch.setattr(
        throttle_class, "THROTTLE_RATES", {**throttle_class.THROTTLE_RATES, scope: rate}
    )


def login(client, username, password=DEFAULT_PASSWORD, **extra):
    return client.post(LOGIN, {"username": username, "password": password}, **extra)


def refresh_with(token):
    client = APIClient()
    client.cookies[COOKIE] = token
    return client.post(REFRESH)


# ---------------------------------------------------------------------------
# client IP / X-Forwarded-For
# ---------------------------------------------------------------------------
def test_num_proxies_defaults_to_zero():
    assert settings.REST_FRAMEWORK["NUM_PROXIES"] == 0


def test_spoofed_forwarded_for_does_not_bypass_login_throttle(monkeypatch):
    set_rate(monkeypatch, LoginRateThrottle, "login", "3/min")
    UserFactory(username="victim")
    client = APIClient()
    codes = [
        login(client, "victim", f"wrong{i}", HTTP_X_FORWARDED_FOR=f"10.0.0.{i}").status_code
        for i in range(5)
    ]
    assert codes == [401, 401, 401, 429, 429]


def test_spoofed_forwarded_for_does_not_bypass_register_throttle(monkeypatch):
    set_rate(monkeypatch, RegisterRateThrottle, "register", "2/hour")
    client = APIClient()
    codes = []
    for i in range(3):
        payload = {
            "username": f"spam{i}",
            "email": f"spam{i}@example.com",
            "password1": "Zx!93kq_long",
            "password2": "Zx!93kq_long",
        }
        codes.append(
            client.post(
                reverse("auth-register"), payload, HTTP_X_FORWARDED_FOR=f"1.2.3.{i}"
            ).status_code
        )
    assert codes == [201, 201, 429]


@pytest.mark.parametrize(
    ("num_proxies", "expected"),
    [(0, "10.9.9.9"), (1, "203.0.113.7"), (2, "198.51.100.1")],
)
def test_client_ip_uses_trusted_proxy_count(settings, num_proxies, expected):
    settings.REST_FRAMEWORK = {**settings.REST_FRAMEWORK, "NUM_PROXIES": num_proxies}
    request = Request(
        APIRequestFactory().post(
            "/login/",
            REMOTE_ADDR="10.9.9.9",
            HTTP_X_FORWARDED_FOR="198.51.100.1, 203.0.113.7",
        )
    )
    assert LoginRateThrottle().get_ident(request) == expected


# ---------------------------------------------------------------------------
# per-username failed-login budget
# ---------------------------------------------------------------------------
class TestLoginFailureThrottle:
    @pytest.fixture(autouse=True)
    def _rate(self, monkeypatch):
        set_rate(monkeypatch, LoginFailureThrottle, "login_failure", "3/hour")

    def test_failures_from_many_ips_lock_the_username(self):
        UserFactory(username="victim")
        codes = [
            login(APIClient(), "victim", f"wrong{i}", REMOTE_ADDR=f"10.0.{i}.1").status_code
            for i in range(3)
        ]
        assert codes == [401, 401, 401]

        blocked = login(APIClient(), "victim", REMOTE_ADDR="10.0.99.1")  # right password too
        assert blocked.status_code == 429
        assert blocked.json()["code"] == "throttled"
        assert 0 < int(blocked["Retry-After"]) <= 3600

    def test_username_key_ignores_case_and_spaces(self):
        UserFactory(username="victim")
        for name in ("victim", "VICTIM", "  Victim "):
            assert login(APIClient(), name, "wrong").status_code == 401
        assert login(APIClient(), "vIcTiM").status_code == 429

    def test_successful_logins_do_not_use_the_budget(self):
        UserFactory(username="regular")
        for _ in range(5):
            assert login(APIClient(), "regular").status_code == 200
        assert login(APIClient(), "regular", "wrong").status_code == 401

    def test_other_usernames_are_unaffected(self):
        UserFactory(username="victim")
        UserFactory(username="bystander")
        for _ in range(3):
            login(APIClient(), "victim", "wrong")
        assert login(APIClient(), "victim").status_code == 429
        assert login(APIClient(), "bystander").status_code == 200

    def test_validation_errors_are_not_counted(self):
        UserFactory(username="victim")
        for _ in range(5):
            assert APIClient().post(LOGIN, {"username": "victim"}).status_code == 400
        assert login(APIClient(), "victim").status_code == 200


# ---------------------------------------------------------------------------
# refresh rotation: grace window for concurrent refreshes
# ---------------------------------------------------------------------------
class TestRefreshGraceWindow:
    def test_duplicate_refresh_gets_the_same_new_pair(self, user):
        old = issue_tokens(user).refresh

        first = refresh_with(old)  # tab A
        second = refresh_with(old)  # tab B, sent before A's Set-Cookie landed

        assert first.status_code == second.status_code == 200
        assert second.json()["access"] == first.json()["access"]
        assert second.cookies[COOKIE].value == first.cookies[COOKIE].value
        assert int(second.cookies[COOKIE]["max-age"]) > 0
        # one descendant only
        assert OutstandingToken.objects.filter(user=user).count() == 2

    def test_new_cookie_keeps_working_after_the_duplicate(self, user):
        old = issue_tokens(user).refresh
        new = refresh_with(old).cookies[COOKIE].value
        refresh_with(old)
        assert refresh_with(new).status_code == 200

    def test_replay_after_the_window_is_401_without_clearing_the_cookie(self, user):
        old = issue_tokens(user).refresh
        assert refresh_with(old).status_code == 200
        cache.clear()  # the grace entry expires after REFRESH_GRACE_SECONDS

        response = refresh_with(old)

        assert response.status_code == 401
        assert response.json()["code"] == "token_not_valid"
        assert COOKIE not in response.cookies  # a newer cookie in the browser survives

    def test_grace_entry_expires(self, user, monkeypatch):
        calls = []
        original = cache.set

        def spy(key, value, timeout=None, *args, **kwargs):
            calls.append((key, timeout))
            return original(key, value, timeout, *args, **kwargs)

        monkeypatch.setattr(tokens.cache, "set", spy)
        refresh_with(issue_tokens(user).refresh)
        assert [timeout for key, timeout in calls if "refresh-grace" in key] == [
            REFRESH_GRACE_SECONDS
        ]

    def test_follows_a_chain_of_rotations(self, user):
        r1 = issue_tokens(user).refresh
        r2 = refresh_with(r1).cookies[COOKIE].value
        third = refresh_with(r2)  # the winner tab refreshed again within the window
        r3 = third.cookies[COOKIE].value

        late = refresh_with(r1)

        assert late.status_code == 200
        assert late.cookies[COOKIE].value == r3
        assert late.json()["access"] == third.json()["access"]

    def test_logout_revokes_the_descendant(self, user):
        r1 = issue_tokens(user).refresh
        r2 = refresh_with(r1).cookies[COOKIE].value
        client = APIClient()
        client.cookies[COOKIE] = r2
        assert client.post(reverse("auth-logout")).status_code == 204

        late = refresh_with(r1)
        assert late.status_code == 401
        assert COOKIE not in late.cookies

    def test_logout_with_a_stale_cookie_revokes_what_it_was_rotated_into(self, user):
        r1 = issue_tokens(user).refresh
        r2 = refresh_with(r1).cookies[COOKIE].value
        client = APIClient()
        client.cookies[COOKIE] = r1  # in-flight logout sent with the pre-rotation cookie
        assert client.post(reverse("auth-logout")).status_code == 204

        assert refresh_with(r2).status_code == 401
        assert refresh_with(r1).status_code == 401

    def test_password_change_revokes_the_descendant(self, user, auth_client):
        r1 = issue_tokens(user).refresh
        refresh_with(r1)
        response = auth_client.post(
            reverse("auth-password-change"),
            {
                "old_password": DEFAULT_PASSWORD,
                "new_password1": "N3w!pass_xyz",
                "new_password2": "N3w!pass_xyz",
            },
        )
        assert response.status_code == 204
        assert refresh_with(r1).status_code == 401

    def test_inactive_user_clears_the_cookie(self, user):
        r1 = issue_tokens(user).refresh
        refresh_with(r1)
        user.is_active = False
        user.save(update_fields=["is_active"])

        response = refresh_with(r1)

        assert response.status_code == 401
        assert response.cookies[COOKIE].value == ""

    def test_losing_a_simultaneous_rotation_returns_the_winners_pair(self, user, monkeypatch):
        """Both requests pass the pre-checks; the unique blacklist row decides the winner."""
        old = issue_tokens(user).refresh
        _, winner = rotate_refresh(old)
        outstanding = OutstandingToken.objects.count()

        real_grace, real_blacklisted = tokens._grace_pair, tokens._is_blacklisted
        state = {"grace": 0, "blacklisted": 0}

        def stale_grace(jti, owner):  # the loser looked before the winner finished
            state["grace"] += 1
            return None if state["grace"] == 1 else real_grace(jti, owner)

        def stale_blacklisted(jti):
            state["blacklisted"] += 1
            return False if state["blacklisted"] == 1 else real_blacklisted(jti)

        monkeypatch.setattr(tokens, "_grace_pair", stale_grace)
        monkeypatch.setattr(tokens, "_is_blacklisted", stale_blacklisted)

        _, loser = rotate_refresh(old)

        assert loser == winner
        assert OutstandingToken.objects.count() == outstanding  # no second descendant


# ---------------------------------------------------------------------------
# GET /auth/config/
# ---------------------------------------------------------------------------
class TestAuthConfig:
    url = reverse("auth-config")

    def test_returns_the_google_client_id(self, api_client, settings):
        settings.GOOGLE_CLIENT_ID = "123-abc.apps.googleusercontent.com"
        response = api_client.get(self.url)
        assert response.status_code == 200
        assert response.json() == {"google_client_id": "123-abc.apps.googleusercontent.com"}
        assert "public" in response["Cache-Control"]
        assert "max-age=300" in response["Cache-Control"]

    def test_null_when_google_is_not_configured(self, api_client, settings):
        settings.GOOGLE_CLIENT_ID = ""
        assert api_client.get(self.url).json() == {"google_client_id": None}

    def test_ignores_a_bad_bearer_header(self, api_client):
        api_client.credentials(HTTP_AUTHORIZATION="Bearer garbage")
        assert api_client.get(self.url).status_code == 200

    def test_is_not_throttled_and_does_not_use_the_anon_budget(self, api_client, monkeypatch):
        set_rate(monkeypatch, AnonRateThrottle, "anon", "2/min")
        for _ in range(10):
            assert api_client.get(self.url).status_code == 200
        # the anonymous budget of other endpoints is untouched
        assert api_client.get(reverse("books-categories")).status_code == 200
