import importlib
import sys
from types import SimpleNamespace

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db.models import OuterRef
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

from accounts.models import Follow, User
from core.db import SubqueryCount
from core.pagination import StandardPagination
from core.permissions import IsOwnerOrReadOnly, IsStaff, is_owner
from core.testing.factories import FollowFactory, ThreadFactory, UserFactory
from core.throttles import AIRateThrottle, LoginRateThrottle, RegisterRateThrottle
from core.utils import collapse_whitespace, parse_bool, parse_int, truncate

rf = APIRequestFactory()


# ---------------------------------------------------------------------------
# pagination
# ---------------------------------------------------------------------------
def _paginate(query: str, items):
    paginator = StandardPagination()
    request = Request(rf.get(f"/items/{query}"))
    page = paginator.paginate_queryset(items, request)
    return paginator.get_paginated_response(page).data


def test_pagination_shape_and_default_size():
    data = _paginate("", list(range(45)))
    assert set(data) == {"count", "next", "previous", "results"}
    assert data["count"] == 45
    assert len(data["results"]) == 20
    assert data["previous"] is None
    assert "page=2" in data["next"]


def test_pagination_page_size_is_capped():
    assert len(_paginate("?page_size=5", list(range(300)))["results"]) == 5
    assert len(_paginate("?page_size=1000", list(range(300)))["results"]) == 100


# ---------------------------------------------------------------------------
# permissions
# ---------------------------------------------------------------------------
@pytest.mark.django_db
class TestPermissions:
    def _request(self, method, user):
        request = getattr(rf, method)("/x/")
        request.user = user
        return request

    def test_is_owner(self):
        thread = ThreadFactory()
        assert is_owner(thread.user, thread)
        assert not is_owner(UserFactory(), thread)
        assert not is_owner(None, thread)

    def test_owner_or_read_only(self):
        thread = ThreadFactory()
        stranger = UserFactory()
        perm = IsOwnerOrReadOnly()
        view = SimpleNamespace()
        assert perm.has_object_permission(self._request("get", stranger), view, thread)
        assert not perm.has_object_permission(self._request("patch", stranger), view, thread)
        assert perm.has_object_permission(self._request("delete", thread.user), view, thread)

    def test_owner_field_override(self):
        follow = FollowFactory()
        view = SimpleNamespace(owner_field="follower")
        request = self._request("delete", follow.follower)
        assert IsOwnerOrReadOnly().has_object_permission(request, view, follow)

    def test_is_staff(self):
        perm = IsStaff()
        assert perm.has_permission(self._request("get", UserFactory(is_staff=True)), None)
        assert not perm.has_permission(self._request("get", UserFactory()), None)


# ---------------------------------------------------------------------------
# throttles / utils / db helpers
# ---------------------------------------------------------------------------
def test_throttle_scopes():
    assert LoginRateThrottle.scope == "login"
    assert RegisterRateThrottle.scope == "register"
    assert AIRateThrottle.scope == "ai"


def test_login_throttle_keys_by_ip_even_when_authenticated():
    request = Request(rf.post("/login/", REMOTE_ADDR="10.0.0.1"))
    key = LoginRateThrottle().get_cache_key(request, None)
    assert key == "throttle_login_10.0.0.1"


def test_utils():
    assert collapse_whitespace("  a \n\t b  ") == "a b"
    assert collapse_whitespace(None) == ""
    assert truncate("가나다라마", 3) == "가나…"
    assert truncate("short", 10) == "short"
    assert truncate("abcdef", 1) == "a"
    assert parse_bool("true") is True
    assert parse_bool("0") is False
    assert parse_bool(None, default=True) is True
    assert parse_int("12") == 12
    assert parse_int("x", default=3) == 3


@pytest.mark.django_db
def test_subquery_count():
    star = UserFactory()
    FollowFactory.create_batch(3, following=star)
    counted = User.objects.annotate(
        followers=SubqueryCount(Follow.objects.filter(following=OuterRef("pk")))
    ).get(pk=star.pk)
    assert counted.followers == 3


# ---------------------------------------------------------------------------
# settings
# ---------------------------------------------------------------------------
@pytest.fixture
def fresh_settings_modules(monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    for name in ("DJANGO_SECRET_KEY", "DJANGO_ALLOWED_HOSTS", "CORS_ALLOWED_ORIGINS"):
        monkeypatch.delenv(name, raising=False)
    names = ["config.settings.base", "config.settings.prod"]
    saved = {name: sys.modules.pop(name, None) for name in names}
    yield monkeypatch
    for name, module in saved.items():
        sys.modules.pop(name, None)
        if module is not None:
            sys.modules[name] = module


def test_prod_settings_fail_fast_without_secret(fresh_settings_modules):
    with pytest.raises(ImproperlyConfigured, match="DJANGO_SECRET_KEY"):
        importlib.import_module("config.settings.prod")


def test_prod_settings_require_hosts_and_cors(fresh_settings_modules):
    fresh_settings_modules.setenv("DJANGO_SECRET_KEY", "x" * 50)
    with pytest.raises(ImproperlyConfigured, match="DJANGO_ALLOWED_HOSTS"):
        importlib.import_module("config.settings.prod")


def test_prod_settings_secure_cookie(fresh_settings_modules):
    fresh_settings_modules.setenv("DJANGO_SECRET_KEY", "x" * 50)
    fresh_settings_modules.setenv("DJANGO_ALLOWED_HOSTS", "api.example.com")
    fresh_settings_modules.setenv("CORS_ALLOWED_ORIGINS", "https://example.com")
    prod = importlib.import_module("config.settings.prod")
    assert prod.DEBUG is False
    assert prod.AUTH_REFRESH_COOKIE_SECURE is True
    assert prod.ALLOWED_HOSTS == ["api.example.com"]
    assert prod.API_DOCS_ENABLED is False


def test_api_docs_not_mounted_outside_dev(client):
    assert client.get("/api/schema/").status_code == 404
