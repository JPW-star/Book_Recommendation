"""Project-wide pytest fixtures (pytest-django)."""

import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from accounts.tokens import issue_tokens
from core.testing.factories import StaffUserFactory, UserFactory


@pytest.fixture(autouse=True)
def _clear_cache():
    """Throttle counters live in the cache; isolate them per test."""
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


def make_auth_client(user) -> APIClient:
    """An APIClient that sends ``Authorization: Bearer <access>`` for ``user``."""
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {issue_tokens(user).access}")
    client.user = user
    return client


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def other_user(db):
    return UserFactory()


@pytest.fixture
def staff_user(db):
    return StaffUserFactory()


@pytest.fixture
def auth_client(user) -> APIClient:
    return make_auth_client(user)


@pytest.fixture
def staff_client(staff_user) -> APIClient:
    return make_auth_client(staff_user)
