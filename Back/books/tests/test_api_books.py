"""GET /books/... endpoints (spec §4.4)."""

from datetime import date, timedelta

import factory
import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from books.models import ShelfEntry
from core.testing.factories import (
    BookFactory,
    CategoryFactory,
    ShelfEntryFactory,
    ThreadFactory,
    UserFactory,
)

pytestmark = pytest.mark.django_db

LIST_URL = reverse("books-list")
AUTOCOMPLETE_URL = reverse("books-autocomplete")
CATEGORIES_URL = reverse("books-categories")
TOP_URL = reverse("books-top")
FEATURED_URL = reverse("books-featured")

BOOK_LIST_FIELDS = {
    "id",
    "title",
    "author",
    "publisher",
    "cover",
    "pubdate",
    "category",
    "customer_review_rank",
    "rating_avg",
    "rating_count",
}


def detail_url(pk):
    return reverse("books-detail", args=[pk])


def ids(results):
    return [row["id"] for row in results]


def rate(book, *ratings):
    for value in ratings:
        ShelfEntryFactory(book=book, rating=value, status=ShelfEntry.Status.READ)


def seq_title(prefix):
    return factory.Sequence(lambda n: f"{prefix} {n}")


def query_count(client, url, params=None) -> int:
    with CaptureQueriesContext(connection) as ctx:
        response = client.get(url, params or {})
    assert response.status_code == 200, response.data
    return len(ctx.captured_queries)


def make_active_books(n, category=None):
    """Books that each have a thread, a rating and a plain shelf entry."""
    extra = {"category": category} if category else {}
    books = BookFactory.create_batch(n, **extra)
    for book in books:
        ThreadFactory(book=book)
        rate(book, 4)
        ShelfEntryFactory(book=book)
    return books


# ---------------------------------------------------------------------------
# GET /books/
# ---------------------------------------------------------------------------
class TestBookList:
    def test_paginated_shape_and_fields(self, api_client):
        BookFactory.create_batch(3)
        response = api_client.get(LIST_URL)
        assert response.status_code == 200
        assert set(response.data) == {"count", "next", "previous", "results"}
        assert response.data["count"] == 3
        row = response.data["results"][0]
        assert set(row) == BOOK_LIST_FIELDS
        assert set(row["category"]) == {"id", "name"}
        assert row["rating_avg"] is None
        assert row["rating_count"] == 0

    def test_page_size(self, api_client):
        BookFactory.create_batch(7)
        response = api_client.get(LIST_URL, {"page_size": 5})
        assert response.data["count"] == 7
        assert len(response.data["results"]) == 5
        assert response.data["next"] is not None
        second = api_client.get(LIST_URL, {"page_size": 5, "page": 2})
        assert len(second.data["results"]) == 2
        # deterministic ordering: the two pages never overlap
        assert not set(ids(response.data["results"])) & set(ids(second.data["results"]))

    def test_page_size_24_and_oversized_page_size(self, api_client):
        BookFactory.create_batch(30)
        assert len(api_client.get(LIST_URL, {"page_size": 24}).data["results"]) == 24
        assert len(api_client.get(LIST_URL, {"page_size": 500}).data["results"]) == 30

    def test_search_matches_title_author_publisher(self, api_client):
        by_title = BookFactory(title="채식주의자")
        by_author = BookFactory(author="채식 연구회")
        by_publisher = BookFactory(publisher="채식출판")
        BookFactory(title="다른 책", author="다른 저자", publisher="다른 출판사")
        response = api_client.get(LIST_URL, {"search": "  채식  "})
        assert set(ids(response.data["results"])) == {by_title.id, by_author.id, by_publisher.id}

    def test_search_requires_every_term(self, api_client):
        both = BookFactory(title="소년이 온다", author="한강")
        BookFactory(title="소년의 시간", author="다른 저자")
        response = api_client.get(LIST_URL, {"search": "한강 소년"})
        assert ids(response.data["results"]) == [both.id]

    def test_search_is_case_insensitive(self, api_client):
        book = BookFactory(title="Clean Code")
        response = api_client.get(LIST_URL, {"search": "clean code"})
        assert ids(response.data["results"]) == [book.id]

    def test_blank_search_returns_everything(self, api_client):
        BookFactory.create_batch(2)
        assert api_client.get(LIST_URL, {"search": "   "}).data["count"] == 2

    def test_search_too_long_is_400(self, api_client):
        response = api_client.get(LIST_URL, {"search": "가" * 101})
        assert response.status_code == 400
        assert response.data["code"] == "validation_error"
        assert "search" in response.data["details"]

    def test_category_filter(self, api_client):
        novel = CategoryFactory(name="소설")
        in_novel = BookFactory.create_batch(2, category=novel)
        BookFactory()
        response = api_client.get(LIST_URL, {"category": novel.id})
        assert set(ids(response.data["results"])) == {b.id for b in in_novel}

    @pytest.mark.parametrize("value", ["abc", "0", "-1", "99999"])
    def test_invalid_category_is_400(self, api_client, value):
        BookFactory()
        response = api_client.get(LIST_URL, {"category": value})
        assert response.status_code == 400
        assert response.data["code"] == "validation_error"
        assert "category" in response.data["details"]

    @pytest.mark.parametrize("value", ["popularity", "-title", "random", "id"])
    def test_unknown_ordering_is_400(self, api_client, value):
        response = api_client.get(LIST_URL, {"ordering": value})
        assert response.status_code == 400
        assert response.data["code"] == "validation_error"
        assert "ordering" in response.data["details"]

    def test_default_and_blank_ordering_is_popularity(self, api_client):
        quiet = BookFactory()
        busy = BookFactory()
        ThreadFactory(book=busy)
        assert ids(api_client.get(LIST_URL).data["results"]) == [busy.id, quiet.id]
        assert ids(api_client.get(LIST_URL, {"ordering": ""}).data["results"]) == [
            busy.id,
            quiet.id,
        ]

    def test_popularity_ordering(self, api_client):
        # popularity = threads*3 + shelf + ratings*2
        threads2 = BookFactory(customer_review_rank=1)  # 6
        ThreadFactory.create_batch(2, book=threads2)
        rated = BookFactory(customer_review_rank=1)  # 1 rated entry = 1 + 2 = 3
        rate(rated, 5)
        shelf2 = BookFactory(customer_review_rank=1)  # 2
        ShelfEntryFactory.create_batch(2, book=shelf2)
        hidden_only = BookFactory(customer_review_rank=1)  # hidden threads don't count -> 0
        ThreadFactory.create_batch(3, book=hidden_only, is_hidden=True)
        # popularity ties: Aladin rank, then newer pubdate, then -id
        tie_high_rank = BookFactory(customer_review_rank=9)
        tie_new = BookFactory(customer_review_rank=5, pubdate=date(2024, 1, 1))
        tie_old_a = BookFactory(customer_review_rank=5, pubdate=date(2020, 1, 1))
        tie_old_b = BookFactory(customer_review_rank=5, pubdate=date(2020, 1, 1))
        tie_no_date = BookFactory(customer_review_rank=5, pubdate=None)

        response = api_client.get(LIST_URL, {"ordering": "-popularity"})
        assert ids(response.data["results"]) == [
            threads2.id,
            rated.id,
            shelf2.id,
            tie_high_rank.id,
            tie_new.id,
            tie_old_b.id,
            tie_old_a.id,
            tie_no_date.id,
            hidden_only.id,
        ]

    def test_rating_ordering(self, api_client):
        high_many = BookFactory()
        rate(high_many, 5, 5, 4)  # 4.67, 3 ratings
        high_few = BookFactory()
        rate(high_few, 5, 4, 5)  # 4.67, 3 ratings -> tie: -customer_review_rank, -id
        top = BookFactory()
        rate(top, 5)  # 5.0
        low = BookFactory()
        rate(low, 1, 2)  # 1.5
        same_avg_more_votes = BookFactory()
        rate(same_avg_more_votes, 5, 5)  # 5.0, 2 ratings -> before `top`
        unrated_high_rank = BookFactory(customer_review_rank=10)
        unrated = BookFactory(customer_review_rank=3)
        ShelfEntryFactory(book=unrated)  # shelf without rating stays unrated

        response = api_client.get(LIST_URL, {"ordering": "-rating"})
        assert ids(response.data["results"]) == [
            same_avg_more_votes.id,
            top.id,
            high_few.id,
            high_many.id,
            low.id,
            unrated_high_rank.id,
            unrated.id,
        ]

    def test_pubdate_ordering_nulls_last(self, api_client):
        no_date = BookFactory(pubdate=None)
        old = BookFactory(pubdate=date(2001, 1, 1))
        new_a = BookFactory(pubdate=date(2024, 5, 1))
        new_b = BookFactory(pubdate=date(2024, 5, 1))
        response = api_client.get(LIST_URL, {"ordering": "-pubdate"})
        assert ids(response.data["results"]) == [new_b.id, new_a.id, old.id, no_date.id]

    def test_title_ordering(self, api_client):
        b = BookFactory(title="나무")
        a2 = BookFactory(title="가방")
        a1 = BookFactory(title="가방")
        c = BookFactory(title="다리")
        response = api_client.get(LIST_URL, {"ordering": "title"})
        assert ids(response.data["results"]) == [a2.id, a1.id, b.id, c.id]

    def test_customer_review_rank_ordering(self, api_client):
        low = BookFactory(customer_review_rank=2)
        high_old = BookFactory(customer_review_rank=10, pubdate=date(2010, 1, 1))
        high_new = BookFactory(customer_review_rank=10, pubdate=date(2020, 1, 1))
        mid_a = BookFactory(customer_review_rank=7, pubdate=None)
        mid_b = BookFactory(customer_review_rank=7, pubdate=None)
        response = api_client.get(LIST_URL, {"ordering": "-customer_review_rank"})
        assert ids(response.data["results"]) == [
            high_new.id,
            high_old.id,
            mid_b.id,
            mid_a.id,
            low.id,
        ]

    def test_stats_in_list(self, api_client):
        book = BookFactory()
        rate(book, 4, 5)
        ShelfEntryFactory(book=book)
        row = api_client.get(LIST_URL).data["results"][0]
        assert row["rating_avg"] == 4.5
        assert row["rating_count"] == 2

    @pytest.mark.parametrize(
        ("ratings", "expected"),
        [
            ((3, 3, 3, 4), 3.3),  # 3.25 rounds half-up (built-in round() gives 3.2)
            ((4, 5, 5), 4.7),  # 4.666...
            ((1, 2, 2), 1.7),  # 1.666...
            ((2, 2, 2, 3), 2.3),  # 2.25
            ((5,), 5.0),
        ],
    )
    def test_rating_avg_rounding(self, api_client, ratings, expected):
        book = BookFactory()
        rate(book, *ratings)
        assert api_client.get(LIST_URL).data["results"][0]["rating_avg"] == expected
        assert api_client.get(detail_url(book.id)).data["rating_avg"] == expected

    @pytest.mark.parametrize(
        "params",
        [
            {},
            {"ordering": "-rating"},
            {"ordering": "title"},
            {"search": "테스트"},
        ],
    )
    def test_constant_query_count(self, api_client, django_assert_max_num_queries, params):
        make_active_books(3)
        small = query_count(api_client, LIST_URL, params)
        make_active_books(22)
        with django_assert_max_num_queries(2):  # COUNT + page
            response = api_client.get(LIST_URL, params)
        assert len(response.data["results"]) == 20
        assert query_count(api_client, LIST_URL, params) == small

    def test_category_filter_query_count(self, api_client, django_assert_max_num_queries):
        category = CategoryFactory()
        make_active_books(25, category=category)
        with django_assert_max_num_queries(3):  # category check + COUNT + page
            response = api_client.get(LIST_URL, {"category": category.id})
        assert response.data["count"] == 25


# ---------------------------------------------------------------------------
# GET /books/autocomplete/
# ---------------------------------------------------------------------------
class TestAutocomplete:
    @pytest.mark.parametrize("q", [None, "", "파", "  파  ", "   "])
    def test_short_query_returns_empty_list(self, api_client, q):
        BookFactory(title="파이썬")
        params = {} if q is None else {"q": q}
        response = api_client.get(AUTOCOMPLETE_URL, params)
        assert response.status_code == 200
        assert response.data == []

    def test_prefix_matches_rank_first(self, api_client):
        author_contains = BookFactory(title="A", author="김파이썬", customer_review_rank=10)
        title_contains = BookFactory(title="혼자 공부하는 파이썬", customer_review_rank=10)
        author_prefix = BookFactory(title="B", author="파이썬재단", customer_review_rank=1)
        title_prefix = BookFactory(title="파이썬 입문", customer_review_rank=1)
        BookFactory(title="자바의 정석", author="남궁성")
        response = api_client.get(AUTOCOMPLETE_URL, {"q": "파이썬"})
        assert ids(response.data) == [
            title_prefix.id,
            author_prefix.id,
            title_contains.id,
            author_contains.id,
        ]
        assert set(response.data[0]) == {"id", "title", "author", "cover"}

    def test_ties_by_review_rank_then_shorter_title(self, api_client):
        long_title = BookFactory(title="데미안 (양장 특별판)", customer_review_rank=9)
        short_title = BookFactory(title="데미안", customer_review_rank=9)
        best = BookFactory(title="데미안 해설", customer_review_rank=10)
        response = api_client.get(AUTOCOMPLETE_URL, {"q": "데미안"})
        assert ids(response.data) == [best.id, short_title.id, long_title.id]

    def test_at_most_eight_results(self, api_client):
        BookFactory.create_batch(12, title=seq_title("해리 포터"))
        response = api_client.get(AUTOCOMPLETE_URL, {"q": "해리"})
        assert len(response.data) == 8

    def test_wildcards_are_literal(self, api_client):
        BookFactory(title="100% 성공 공부법")
        BookFactory(title="1000 문제")
        response = api_client.get(AUTOCOMPLETE_URL, {"q": "0%"})
        assert [row["title"] for row in response.data] == ["100% 성공 공부법"]

    def test_single_cheap_query(self, api_client, django_assert_num_queries):
        BookFactory.create_batch(10, title=seq_title("코스모스"))
        with django_assert_num_queries(1):
            api_client.get(AUTOCOMPLETE_URL, {"q": "코스모스"})


# ---------------------------------------------------------------------------
# GET /books/categories/
# ---------------------------------------------------------------------------
class TestCategories:
    def test_ordered_with_book_count_and_not_paginated(self, api_client):
        second = CategoryFactory(name="두번째", slug="second", order=2)
        first = CategoryFactory(name="첫번째", slug="first", order=1)
        empty = CategoryFactory(name="빈 분류", slug="empty", order=3)
        BookFactory.create_batch(2, category=first)
        BookFactory(category=second)
        response = api_client.get(CATEGORIES_URL)
        assert response.status_code == 200
        assert isinstance(response.data, list)
        assert response.data == [
            {"id": first.id, "name": "첫번째", "slug": "first", "book_count": 2},
            {"id": second.id, "name": "두번째", "slug": "second", "book_count": 1},
            {"id": empty.id, "name": "빈 분류", "slug": "empty", "book_count": 0},
        ]

    def test_single_query(self, api_client, django_assert_num_queries):
        for i in range(5):
            BookFactory.create_batch(3, category=CategoryFactory(order=i))
        with django_assert_num_queries(1):
            api_client.get(CATEGORIES_URL)


# ---------------------------------------------------------------------------
# GET /books/top/ and /books/featured/
# ---------------------------------------------------------------------------
class TestTopAndFeatured:
    def test_top_returns_ten_by_popularity(self, api_client):
        BookFactory.create_batch(12, customer_review_rank=1)
        popular = BookFactory(customer_review_rank=1)
        ThreadFactory(book=popular)
        response = api_client.get(TOP_URL)
        assert response.status_code == 200
        assert isinstance(response.data, list)
        assert len(response.data) == 10
        assert response.data[0]["id"] == popular.id
        assert set(response.data[0]) == BOOK_LIST_FIELDS

    def test_top_without_community_data_uses_aladin_rank_then_pubdate(self, api_client):
        today = date(2025, 1, 1)
        old_best = BookFactory(customer_review_rank=10, pubdate=today - timedelta(days=900))
        new_best = BookFactory(customer_review_rank=10, pubdate=today)
        mid = BookFactory(customer_review_rank=7, pubdate=today)
        response = api_client.get(TOP_URL)
        assert ids(response.data) == [new_best.id, old_best.id, mid.id]

    def test_featured_books_first(self, api_client):
        featured = BookFactory.create_batch(4, is_featured=True)
        popular = BookFactory()
        ThreadFactory.create_batch(3, book=popular)
        ThreadFactory(book=featured[2])
        response = api_client.get(FEATURED_URL)
        assert response.status_code == 200
        result = ids(response.data)
        assert len(result) == 3
        assert set(result) <= {b.id for b in featured}
        assert result[0] == featured[2].id  # most popular featured first

    def test_featured_falls_back_to_popular(self, api_client):
        books = BookFactory.create_batch(5, customer_review_rank=1)
        ThreadFactory.create_batch(2, book=books[3])
        ThreadFactory(book=books[1])
        response = api_client.get(FEATURED_URL)
        assert ids(response.data)[:2] == [books[3].id, books[1].id]
        assert len(response.data) == 3

    def test_featured_topped_up_without_duplicates(self, api_client):
        featured = BookFactory(is_featured=True, customer_review_rank=1)
        popular = BookFactory()
        ThreadFactory.create_batch(2, book=popular)
        BookFactory(customer_review_rank=1)
        response = api_client.get(FEATURED_URL)
        result = ids(response.data)
        assert result[:2] == [featured.id, popular.id]
        assert len(result) == len(set(result)) == 3

    def test_query_counts(self, api_client, django_assert_max_num_queries):
        make_active_books(15)
        with django_assert_max_num_queries(1):
            api_client.get(TOP_URL)
        with django_assert_max_num_queries(2):
            api_client.get(FEATURED_URL)


# ---------------------------------------------------------------------------
# GET /books/{id}/
# ---------------------------------------------------------------------------
class TestBookDetail:
    def test_shape_and_stats(self, api_client):
        book = BookFactory(subtitle="부제", description="소개", isbn13="9791234567890")
        rate(book, 5, 5, 3)
        ShelfEntryFactory(book=book)  # unrated shelf entry
        ThreadFactory.create_batch(2, book=book)
        ThreadFactory(book=book, is_hidden=True)

        response = api_client.get(detail_url(book.id))
        assert response.status_code == 200
        data = response.data
        assert set(data) == BOOK_LIST_FIELDS | {
            "subtitle",
            "description",
            "isbn13",
            "threads_count",
            "shelf_count",
            "rating_distribution",
            "my_shelf",
        }
        assert data["subtitle"] == "부제"
        assert data["isbn13"] == "9791234567890"
        assert data["threads_count"] == 2  # hidden thread excluded
        assert data["shelf_count"] == 4
        assert data["rating_count"] == 3
        assert data["rating_avg"] == 4.3
        assert data["rating_distribution"] == {"1": 0, "2": 0, "3": 1, "4": 0, "5": 2}
        assert data["my_shelf"] is None

    def test_distribution_has_every_key_without_ratings(self, api_client):
        book = BookFactory()
        data = api_client.get(detail_url(book.id)).data
        assert data["rating_distribution"] == {str(i): 0 for i in range(1, 6)}
        assert data["rating_avg"] is None

    def test_my_shelf_for_authenticated_user(self, auth_client, user, other_user):
        book = BookFactory()
        entry = ShelfEntryFactory(
            user=user,
            book=book,
            status=ShelfEntry.Status.READ,
            rating=4,
            finished_at=date(2025, 3, 1),
        )
        ShelfEntryFactory(user=other_user, book=book, rating=1)
        my_shelf = auth_client.get(detail_url(book.id)).data["my_shelf"]
        assert my_shelf == {
            "id": entry.id,
            "status": "READ",
            "rating": 4,
            "started_at": None,
            "finished_at": "2025-03-01",
            "updated_at": my_shelf["updated_at"],
        }

    def test_my_shelf_null_when_not_on_my_shelf(self, auth_client, other_user):
        book = BookFactory()
        ShelfEntryFactory(user=other_user, book=book)
        assert auth_client.get(detail_url(book.id)).data["my_shelf"] is None

    def test_unknown_book_is_404(self, api_client):
        response = api_client.get(detail_url(999999))
        assert response.status_code == 404
        assert response.data["code"] == "not_found"

    def test_query_count(self, auth_client, user, django_assert_max_num_queries):
        book = BookFactory()
        for _ in range(10):
            ShelfEntryFactory(book=book, rating=3, user=UserFactory())
        ShelfEntryFactory(book=book, user=user)
        # auth user + book + distribution + my_shelf
        with django_assert_max_num_queries(4):
            response = auth_client.get(detail_url(book.id))
        assert response.data["my_shelf"] is not None
