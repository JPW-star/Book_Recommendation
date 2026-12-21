"""List endpoints run a fixed number of SQL queries regardless of the page length (spec §1.2)."""

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from core.testing.factories import (
    CommentFactory,
    FollowFactory,
    ShelfEntryFactory,
    ThreadFactory,
    ThreadLikeFactory,
    UserFactory,
)

pytestmark = pytest.mark.django_db

# count + page (+ 1 for the JWT user lookup when authenticated)
MAX_LIST_QUERIES = 3


def count_queries(client, url, params=None) -> int:
    with CaptureQueriesContext(connection) as ctx:
        response = client.get(url, params or {})
    assert response.status_code == 200, response.content
    return len(ctx.captured_queries)


def make_threads(n, **kwargs):
    threads = ThreadFactory.create_batch(n, **kwargs)
    for thread in threads:
        ThreadLikeFactory(thread=thread)
        CommentFactory(thread=thread)
        ShelfEntryFactory(user=thread.user, book=thread.book, rating=3)
    return threads


@pytest.mark.parametrize("authenticated", [False, True])
@pytest.mark.parametrize("params", [{}, {"ordering": "-like_count"}, {"search": "스레드"}])
def test_thread_list(api_client, auth_client, django_assert_max_num_queries, authenticated, params):
    client = auth_client if authenticated else api_client
    url = reverse("threads-list")
    make_threads(3)
    small = count_queries(client, url, params)
    make_threads(17)
    with django_assert_max_num_queries(MAX_LIST_QUERIES):
        large = client.get(url, params)
    assert len(large.json()["results"]) == 20
    assert count_queries(client, url, params) == small


def test_following_feed(user, auth_client, django_assert_max_num_queries):
    author = UserFactory()
    FollowFactory(follower=user, following=author)
    url = reverse("threads-list")
    make_threads(3, user=author)
    small = count_queries(auth_client, url, {"feed": "following"})
    make_threads(17, user=author)
    with django_assert_max_num_queries(MAX_LIST_QUERIES):
        auth_client.get(url, {"feed": "following"})
    assert count_queries(auth_client, url, {"feed": "following"}) == small


def test_user_threads(api_client, django_assert_max_num_queries):
    author = UserFactory()
    url = reverse("users-threads", args=[author.username])
    make_threads(3, user=author)
    small = count_queries(api_client, url)
    make_threads(17, user=author)
    with django_assert_max_num_queries(MAX_LIST_QUERIES):  # author lookup + count + page
        api_client.get(url)
    assert count_queries(api_client, url) == small


def test_top_threads(auth_client, django_assert_max_num_queries):
    url = reverse("threads-top")
    make_threads(3)
    small = count_queries(auth_client, url)
    make_threads(17)
    with django_assert_max_num_queries(3):  # user + recent window (+ all-time fill)
        auth_client.get(url)
    assert count_queries(auth_client, url) <= small


def test_comment_list(auth_client, django_assert_max_num_queries):
    thread = ThreadFactory()
    url = reverse("threads-comments", args=[thread.pk])
    CommentFactory.create_batch(3, thread=thread)
    small = count_queries(auth_client, url)
    CommentFactory.create_batch(17, thread=thread)
    with django_assert_max_num_queries(4):  # user + thread + count + page
        response = auth_client.get(url)
    assert len(response.json()["results"]) == 20
    assert count_queries(auth_client, url) == small


def test_thread_detail(auth_client, django_assert_max_num_queries):
    thread = make_threads(1)[0]
    with django_assert_max_num_queries(2):  # user + thread
        auth_client.get(reverse("threads-detail", args=[thread.pk]))
