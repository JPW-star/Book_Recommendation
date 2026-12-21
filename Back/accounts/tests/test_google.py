from unittest import mock

import pytest
from django.urls import reverse
from google.auth import exceptions as google_exceptions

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


def google_login(client, credential="fake-id-token"):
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
