import base64
import json
from unittest import mock

import pytest
from django.urls import reverse
from google.auth import exceptions as google_exceptions

from accounts import google
from accounts.models import User
from accounts.services import generate_unique_username, normalize_username_base
from core.testing.factories import GoogleUserFactory, UserFactory

pytestmark = pytest.mark.django_db

VERIFY = "accounts.google.id_token.verify_oauth2_token"


def idinfo(**overrides):
    return {
        "iss": "https://accounts.google.com",
        "sub": "1234567890",
        "email": "New.Reader@gmail.com",
        "email_verified": True,
        "name": "New Reader",
        **overrides,
    }


def fake_jwt(kid="test-kid", alg="RS256"):
    """Shaped like a signed JWT (the signature itself is checked by the mocked verifier)."""
    header = base64.urlsafe_b64encode(json.dumps({"alg": alg, "kid": kid}).encode()).decode()
    return f"{header.rstrip('=')}.eyJzdWIiOiIxIn0.c2ln"


FAKE_CREDENTIAL = fake_jwt()


def google_login(client, credential=FAKE_CREDENTIAL):
    return client.post(reverse("auth-google"), {"credential": credential}, format="json")


def test_creates_new_user_with_unusable_password(api_client, settings):
    with mock.patch(VERIFY, return_value=idinfo()) as verify:
        response = google_login(api_client)

    assert response.status_code == 200
    body = response.json()
    assert body["created"] is True
    assert body["access"]
    assert body["user"]["has_google"] is True
    assert body["user"]["has_password"] is False
    assert "refresh_token" in response.cookies

    user = User.objects.get(google_sub="1234567890")
    assert user.username == "new_reader"
    assert user.email == "New.Reader@gmail.com"
    assert not user.has_usable_password()
    assert verify.call_args.kwargs["audience"] == settings.GOOGLE_CLIENT_ID


def test_existing_linked_account_logs_in(api_client):
    linked = GoogleUserFactory(google_sub="1234567890", email="whatever@gmail.com")

    with mock.patch(VERIFY, return_value=idinfo()):
        response = google_login(api_client)

    assert response.status_code == 200
    assert response.json()["created"] is False
    assert response.json()["user"]["id"] == linked.pk
    assert User.objects.count() == 1


def test_unlinked_local_account_with_same_email_is_409(api_client):
    local = UserFactory(email="new.reader@GMAIL.com")  # case-insensitive match

    with mock.patch(VERIFY, return_value=idinfo()):
        response = google_login(api_client)

    assert response.status_code == 409
    assert response.json()["code"] == "email_conflict"
    local.refresh_from_db()
    assert local.google_sub is None  # never auto-linked (pre-account hijack)


def test_unverified_email_is_rejected(api_client):
    with mock.patch(VERIFY, return_value=idinfo(email_verified=False)):
        response = google_login(api_client)

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_google_token"
    assert not User.objects.exists()


@pytest.mark.parametrize(
    "error", [ValueError("bad token"), google_exceptions.GoogleAuthError("wrong issuer")]
)
def test_invalid_token_is_400(api_client, error):
    with mock.patch(VERIFY, side_effect=error):
        response = google_login(api_client)

    assert response.status_code == 400
    assert response.json()["code"] == "invalid_google_token"


def test_google_outage_is_503(api_client):
    with mock.patch(VERIFY, side_effect=google_exceptions.TransportError("down")):
        response = google_login(api_client)
    assert response.status_code == 503
    assert response.json()["code"] == "google_unavailable"


def test_not_configured_is_503(api_client, settings):
    settings.GOOGLE_CLIENT_ID = ""
    response = google_login(api_client)
    assert response.status_code == 503
    assert response.json()["code"] == "google_login_disabled"


def test_missing_credential_is_validation_error(api_client):
    response = api_client.post(reverse("auth-google"), {}, format="json")
    assert response.status_code == 400
    assert "credential" in response.json()["details"]


def test_username_collision_gets_numeric_suffix(api_client):
    UserFactory(username="new_reader", email="someone@example.com")

    with mock.patch(VERIFY, return_value=idinfo()):
        response = google_login(api_client)

    assert response.status_code == 200
    assert response.json()["user"]["username"] == "new_reader1"


def test_inactive_linked_account_is_forbidden(api_client):
    GoogleUserFactory(google_sub="1234567890", is_active=False)
    with mock.patch(VERIFY, return_value=idinfo()):
        response = google_login(api_client)
    assert response.status_code == 403
    assert response.json()["code"] == "account_inactive"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("New.Reader", "new_reader"),
        ("a", "a_user"),
        ("", "user"),
        ("김독서", "user"),
        ("very.long.local.part.of.email", "very_long_local"),
        ("__x__", "x_user"),
    ],
)
def test_normalize_username_base(raw, expected):
    assert normalize_username_base(raw) == expected


def test_generate_unique_username_respects_max_length():
    base = "a" * 16
    UserFactory(username=base)
    candidate = generate_unique_username(base)
    assert candidate == f"{base}1"
    assert len(candidate) <= 20


def test_generate_unique_username_avoids_reserved_names():
    assert generate_unique_username("admin") == "admin1"


# ---------------------------------------------------------------------------
# certificate transport: cached, short timeout, no fetch for junk credentials
# ---------------------------------------------------------------------------
class FakeCertsResponse:
    def __init__(self, status=200, certs=None, max_age=300):
        self.status = status
        self.headers = {"cache-control": f"public, max-age={max_age}"}
        self.data = json.dumps(certs if certs is not None else {"test-kid": "PEM"}).encode()


class FakeInner:
    """Stands in for google-auth's requests transport; records every network call."""

    def __init__(self, *responses, error=None):
        self.responses = list(responses) or [FakeCertsResponse()]
        self.error = error
        self.calls = []

    def __call__(self, url, method="GET", body=None, headers=None, timeout=None, **kwargs):
        self.calls.append({"url": url, "method": method, "timeout": timeout})
        if self.error is not None:
            raise self.error
        return self.responses[min(len(self.calls), len(self.responses)) - 1]


@pytest.fixture
def certs(monkeypatch):
    """Install a fresh caching transport over a fake network; verify() decodes nothing."""

    def install(*responses, error=None, clock=None):
        inner = FakeInner(*responses, error=error)
        transport = google.CachingCertsRequest(inner=inner)
        if clock is not None:
            monkeypatch.setattr(transport, "_now", clock)
        monkeypatch.setattr(google, "_transport", transport)
        return inner

    return install


def fake_decode(credential, request, audience=None, clock_skew_in_seconds=0):
    """Plays verify_oauth2_token: fetches the certs through ``request`` like the real one."""
    response = request(google.CERTS_URL, method="GET")
    if response.status != 200:
        raise google_exceptions.TransportError("bad status")
    return idinfo()


@pytest.mark.parametrize(
    "credential",
    [
        "fake-id-token",
        "a.b",
        "a..c",
        fake_jwt(alg="HS256"),
        "!!!.eyJ9.c2ln",
        fake_jwt(kid=""),
    ],
)
def test_junk_credentials_are_rejected_without_any_fetch(api_client, certs, credential):
    inner = certs()
    with mock.patch(VERIFY, side_effect=fake_decode) as verify:
        response = google_login(api_client, credential=credential)
    assert response.status_code == 400
    assert response.json()["code"] == "invalid_google_token"
    assert inner.calls == []
    verify.assert_not_called()


def test_certificates_are_fetched_once_and_reused(api_client, certs):
    inner = certs()
    with mock.patch(VERIFY, side_effect=fake_decode):
        assert google_login(api_client).status_code == 200
        assert google_login(api_client).status_code == 200
        assert google_login(api_client).status_code == 200
    assert len(inner.calls) == 1
    assert inner.calls[0]["url"] == google.CERTS_URL
    assert inner.calls[0]["timeout"] == 5


def test_certificates_are_refetched_after_max_age(api_client, certs):
    now = [1000.0]
    inner = certs(FakeCertsResponse(max_age=60), clock=lambda: now[0])
    with mock.patch(VERIFY, side_effect=fake_decode):
        google_login(api_client)
        now[0] += 59
        google_login(api_client)
        now[0] += 2
        google_login(api_client)
    assert len(inner.calls) == 2


def test_unknown_key_id_refetches_at_most_once_a_minute(api_client, certs):
    now = [1000.0]
    inner = certs(clock=lambda: now[0])
    rotated = fake_jwt(kid="new-kid")
    with mock.patch(VERIFY, side_effect=fake_decode):
        google_login(api_client)  # caches {"test-kid"}
        google_login(api_client, credential=rotated)  # fetched just now: no refetch
        assert len(inner.calls) == 1
        now[0] += 61
        google_login(api_client, credential=rotated)
        google_login(api_client, credential=rotated)
    assert len(inner.calls) == 2


def test_network_failure_is_503_and_not_cached(api_client, certs):
    inner = certs(error=google_exceptions.TransportError("timed out"))
    with mock.patch(VERIFY, side_effect=fake_decode):
        first = google_login(api_client)
        second = google_login(api_client)
    assert first.status_code == second.status_code == 503
    assert first.json()["code"] == "google_unavailable"
    assert len(inner.calls) == 2  # a failure is retried on the next sign-in


def test_bad_status_from_google_is_503(api_client, certs):
    certs(FakeCertsResponse(status=500))
    with mock.patch(VERIFY, side_effect=fake_decode):
        response = google_login(api_client)
    assert response.status_code == 503
