import pytest
from django.urls import reverse

from books.models import ShelfEntry
from core.testing.factories import (
    BookFactory,
    RecommendationFeedbackFactory,
    RecommendationLogFactory,
    ShelfEntryFactory,
    ThreadFactory,
)
from core.throttles import AIRateThrottle
from recommendations.clients import override_clients
from recommendations.errors import AIParseError, AIServiceError, AITimeout
from recommendations.models import RecommendationLog
from recommendations.prompts import curator
from recommendations.schemas import QueryExpansion
from recommendations.views import RecommendView

from .fakes import FakeEmbedder, FakeLLM, candidate_ids

pytestmark = pytest.mark.django_db

URL = reverse("recommendations-create")
BOOK_LIST_KEYS = {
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


def payload(catalog, **extra):
    return {"category": catalog.novel.pk, "mood": "calm", "difficulty": "easy", **extra}


def item_ids(response):
    return [item["book"]["id"] for item in response.json()["items"]]


# ---------------------------------------------------------------------------
# auth / validation
# ---------------------------------------------------------------------------
def test_requires_login(api_client, catalog):
    response = api_client.post(URL, payload(catalog), format="json")
    assert response.status_code == 401
    assert response.json()["code"] == "not_authenticated"


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"mood": "잔잔한"}, "mood"),  # labels are not accepted, only codes
        ({"mood": None}, "mood"),
        ({"difficulty": "impossible"}, "difficulty"),
        ({"category": 999999}, "category"),
        ({"category": "소설"}, "category"),
        ({"extra_request": "가" * 301}, "extra_request"),
    ],
)
def test_validation_errors(auth_client, catalog, override, field):
    response = auth_client.post(URL, {**payload(catalog), **override}, format="json")
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "validation_error"
    assert field in body["details"]
    assert not RecommendationLog.objects.exists()


def test_missing_required_fields(auth_client, db):
    response = auth_client.post(URL, {}, format="json")
    assert response.status_code == 400
    assert set(response.json()["details"]) >= {"mood", "difficulty"}


def test_extra_request_of_300_chars_is_accepted(auth_client, catalog):
    response = auth_client.post(URL, payload(catalog, extra_request="가" * 300), format="json")
    assert response.status_code == 200


# ---------------------------------------------------------------------------
# AI success path
# ---------------------------------------------------------------------------
def test_ai_success_returns_three_items_and_writes_log(
    auth_client, user, catalog, fake_llm, index_books
):
    index_books()
    response = auth_client.post(URL, payload(catalog), format="json")

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "AI"
    assert body["fallback_reason"] is None
    assert set(body) == {"id", "source", "fallback_reason", "items"}
    assert len(body["items"]) == 3
    for item in body["items"]:
        assert set(item["book"]) == BOOK_LIST_KEYS
        assert item["reason"] == f"추천 이유 {item['book']['id']}"

    log = RecommendationLog.objects.get(pk=body["id"])
    assert log.user == user
    assert log.source == RecommendationLog.Source.AI
    assert log.book_ids == item_ids(response)
    assert log.reasons == {str(i["book"]["id"]): i["reason"] for i in body["items"]}
    assert log.prompt_version == curator.PROMPT_VERSION
    assert log.latency_ms >= 0
    assert log.params == {
        "category": catalog.novel.pk,
        "category_name": "소설",
        "mood": "calm",
        "difficulty": "easy",
        "extra_request": "",
        "_fallback_reason": None,
    }
    assert log.expanded_query.startswith("분야: 소설.")
    # no extra_request -> no expansion call; exactly one curator call
    assert len(fake_llm.expansion_calls) == 0
    assert len(fake_llm.curator_calls) == 1


def test_category_is_preferred_and_search_widens(auth_client, catalog, fake_llm, index_books):
    index_books()
    response = auth_client.post(URL, payload(catalog), format="json")
    assert response.status_code == 200
    ids = candidate_ids(fake_llm.curator_calls[0].messages)
    novel_ids = {book.pk for book in catalog.novel_books}
    science_ids = {book.pk for book in catalog.science_books}
    # 8 novels < k, so the search widened to the other category, novels ranked first
    assert set(ids[: len(novel_ids)]) == novel_ids
    assert science_ids & set(ids)


def test_candidates_exclude_shelf_threads_editions_and_dislikes(
    auth_client, user, catalog, fake_llm, index_books
):
    shelf_book, thread_book, disliked = catalog.novel_books[:3]
    edition = BookFactory(
        category=catalog.novel,
        title=f"{shelf_book.title} (리커버 특별판)",
        description=shelf_book.description,
    )
    ShelfEntryFactory(user=user, book=shelf_book, status=ShelfEntry.Status.READ)
    ThreadFactory(user=user, book=thread_book)
    log = RecommendationLogFactory(user=user, book_ids=[disliked.pk])
    RecommendationFeedbackFactory(log=log, user=user, book=disliked, value=-1)
    index_books()

    auth_client.post(URL, payload(catalog), format="json")
    ids = candidate_ids(fake_llm.curator_calls[0].messages)
    assert shelf_book.pk not in ids
    assert thread_book.pk not in ids
    assert disliked.pk not in ids
    assert edition.pk not in ids


def test_candidates_are_capped(auth_client, catalog, fake_llm, index_books, settings):
    settings.AI_CANDIDATES = 5
    index_books()
    auth_client.post(URL, payload(catalog), format="json")
    assert len(candidate_ids(fake_llm.curator_calls[0].messages)) == 5


def test_hallucinated_and_duplicate_ids_are_dropped(auth_client, user, catalog, index_books):
    shelf_book = catalog.novel_books[0]
    ShelfEntryFactory(user=user, book=shelf_book)
    index_books()

    def script(ids):
        return [
            (999999, "없는 책"),
            (shelf_book.pk, "서재에 있는 책"),
            (ids[0], "첫 번째"),
            (ids[0], "중복"),
            (ids[1], "두 번째"),
            (ids[2], "세 번째"),
        ]

    with override_clients(llm=FakeLLM(curator=script)):
        response = auth_client.post(URL, payload(catalog), format="json")

    body = response.json()
    assert body["source"] == "AI"
    assert [item["reason"] for item in body["items"]] == ["첫 번째", "두 번째", "세 번째"]
    assert 999999 not in item_ids(response)
    assert shelf_book.pk not in item_ids(response)


def test_top_up_when_llm_returns_fewer_than_three(auth_client, catalog, index_books):
    index_books()
    picked = {}

    def script(ids):
        picked["ids"] = ids[:2]
        return [(ids[0], "하나"), (ids[1], "둘")]

    with override_clients(llm=FakeLLM(curator=script)):
        response = auth_client.post(URL, payload(catalog), format="json")

    body = response.json()
    assert body["source"] == "FALLBACK"
    assert len(body["items"]) == 3
    assert item_ids(response)[:2] == picked["ids"]
    assert [item["reason"] for item in body["items"][:2]] == ["하나", "둘"]
    third = body["items"][2]
    assert third["book"]["id"] not in picked["ids"]
    assert third["book"]["category"]["id"] == catalog.novel.pk
    log = RecommendationLog.objects.get(pk=body["id"])
    assert log.source == RecommendationLog.Source.FALLBACK
    assert log.prompt_version == curator.PROMPT_VERSION


def test_reasons_are_trimmed_and_must_be_korean(auth_client, catalog, index_books):
    index_books()

    def script(ids):
        return [(ids[0], "가" * 500), (ids[1], "   "), (ids[2], "Great book!")]

    with override_clients(llm=FakeLLM(curator=script)):
        response = auth_client.post(URL, payload(catalog), format="json")

    reasons = [item["reason"] for item in response.json()["items"]]
    assert len(reasons[0]) == 200
    assert reasons[1] == reasons[2] == "요청하신 분위기와 잘 어울리는 책이에요."


def test_without_category_searches_everything(auth_client, catalog, fake_llm, index_books):
    index_books()
    response = auth_client.post(
        URL, {"category": None, "mood": "calm", "difficulty": "easy"}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["source"] == "AI"
    assert RecommendationLog.objects.get().params["category"] is None


# ---------------------------------------------------------------------------
# expansion + caching
# ---------------------------------------------------------------------------
def test_expansion_only_with_extra_request_and_cached(
    auth_client, catalog, fake_llm, fake_embedder, index_books
):
    index_books()
    first = auth_client.post(URL, payload(catalog, extra_request="  우주   여행 "), format="json")
    second = auth_client.post(URL, payload(catalog, extra_request="우주 여행"), format="json")

    assert first.status_code == second.status_code == 200
    assert len(fake_llm.expansion_calls) == 1
    assert fake_llm.expansion_calls[0].retries == 0  # optional call: no retries
    assert len(fake_llm.curator_calls) == 2
    # identical final query -> the query embedding is cached too
    assert len(fake_embedder.calls) == 1
    log = RecommendationLog.objects.order_by("id").first()
    assert log.params["extra_request"] == "우주 여행"
    assert fake_llm.expansion in log.expanded_query


def test_failed_expansion_is_not_fatal(auth_client, catalog, fake_embedder, index_books):
    index_books()

    class FlakyLLM(FakeLLM):
        def parse(self, *, messages, schema, **kwargs):
            if schema is QueryExpansion:
                raise AITimeout()
            return super().parse(messages=messages, schema=schema, **kwargs)

    with override_clients(llm=FlakyLLM()):
        response = auth_client.post(URL, payload(catalog, extra_request="우주"), format="json")
    assert response.json()["source"] == "AI"


# ---------------------------------------------------------------------------
# fallback
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "scenario",
    [
        "no_key",
        "empty_store",
        "model_mismatch",
        "llm_timeout",
        "llm_api_error",
        "llm_parse_error",
        "llm_unexpected_error",
        "embedding_timeout",
    ],
)
def test_fallback_triggers(auth_client, user, catalog, index_books, fake_embedder, scenario):
    llm = FakeLLM()
    embedder = fake_embedder
    if scenario != "empty_store":
        index_books()
    if scenario == "no_key":
        llm = None
    elif scenario == "model_mismatch":
        embedder = FakeEmbedder(model="another-embedding-model")
    elif scenario == "llm_timeout":
        llm = FakeLLM(error=AITimeout())
    elif scenario == "llm_api_error":
        llm = FakeLLM(error=AIServiceError(status_code=500))
    elif scenario == "llm_parse_error":
        llm = FakeLLM(error=AIParseError())
    elif scenario == "llm_unexpected_error":
        llm = FakeLLM(error=RuntimeError("boom sk-secret-123 Traceback"))
    elif scenario == "embedding_timeout":
        embedder.error = AITimeout()

    with override_clients(llm=llm, embedder=embedder):
        response = auth_client.post(URL, payload(catalog), format="json")

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "FALLBACK"
    assert len(body["items"]) == 3
    assert all(item["book"]["category"]["id"] == catalog.novel.pk for item in body["items"])
    assert all(item["reason"] for item in body["items"])
    assert b"sk-secret" not in response.content
    assert b"Traceback" not in response.content
    log = RecommendationLog.objects.get(pk=body["id"])
    assert log.source == RecommendationLog.Source.FALLBACK
    assert log.book_ids == item_ids(response)
    if scenario in {"no_key", "empty_store", "model_mismatch"}:
        # nothing paid for when the pipeline cannot work
        assert llm is None or llm.calls == []
        assert embedder.calls == []


def test_fallback_orders_by_popularity_and_excludes_shelf(auth_client, user, catalog):
    books = catalog.novel_books
    ThreadFactory(book=books[5])  # popularity 3, but on the user's shelf below
    ShelfEntryFactory(user=user, book=books[5])
    ShelfEntryFactory(book=books[3])
    ShelfEntryFactory(book=books[3])  # popularity 2
    books[7].customer_review_rank = 10
    books[7].save()

    response = auth_client.post(URL, payload(catalog), format="json")

    body = response.json()
    assert body["source"] == "FALLBACK"
    ids = item_ids(response)
    assert ids[:2] == [books[3].pk, books[7].pk]
    assert books[5].pk not in ids


def test_fallback_widens_when_category_is_too_small(auth_client, user, catalog):
    for book in catalog.science_books[:3]:
        ShelfEntryFactory(user=user, book=book)
    response = auth_client.post(URL, payload(catalog, category=catalog.science.pk), format="json")
    body = response.json()
    categories = [item["book"]["category"]["id"] for item in body["items"]]
    assert len(categories) == 3
    assert categories[:2] == [catalog.science.pk] * 2
    assert categories[2] == catalog.novel.pk


# ---------------------------------------------------------------------------
# throttle
# ---------------------------------------------------------------------------
def test_ai_throttle_scope_is_applied(auth_client, catalog, monkeypatch):
    assert AIRateThrottle in RecommendView.throttle_classes
    monkeypatch.setattr(AIRateThrottle, "THROTTLE_RATES", {"ai": "2/hour"})

    statuses = [auth_client.post(URL, payload(catalog), format="json") for _ in range(3)]

    assert [r.status_code for r in statuses] == [200, 200, 429]
    assert statuses[2].json()["code"] == "throttled"
    assert RecommendationLog.objects.count() == 2


# ---------------------------------------------------------------------------
# fallback_reason (POST response + history)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("scenario", "expected"),
    [
        ("no_key", "not_configured"),
        ("empty_store", "not_configured"),
        ("model_mismatch", "not_configured"),
        ("auth_error", "not_configured"),
        ("llm_timeout", "unavailable"),
        ("llm_api_error", "unavailable"),
        ("llm_parse_error", "unavailable"),
        ("llm_refusal", "unavailable"),
        ("llm_unexpected_error", "unavailable"),
        ("embedding_timeout", "unavailable"),
        ("no_valid_picks", "unavailable"),
    ],
)
def test_fallback_reason(auth_client, catalog, index_books, fake_embedder, scenario, expected):
    llm = FakeLLM()
    embedder = fake_embedder
    if scenario != "empty_store":
        index_books()
    if scenario == "no_key":
        llm = None
    elif scenario == "model_mismatch":
        embedder = FakeEmbedder(model="another-embedding-model")
    elif scenario == "auth_error":
        llm = FakeLLM(error=AIServiceError(status_code=401))
    elif scenario == "llm_timeout":
        llm = FakeLLM(error=AITimeout())
    elif scenario == "llm_api_error":
        llm = FakeLLM(error=AIServiceError(status_code=500))
    elif scenario == "llm_parse_error":
        llm = FakeLLM(error=AIParseError())
    elif scenario == "llm_refusal":
        llm = FakeLLM(error=AIParseError("llm_refusal"))
    elif scenario == "llm_unexpected_error":
        llm = FakeLLM(error=RuntimeError("boom"))
    elif scenario == "embedding_timeout":
        embedder.error = AITimeout()
    elif scenario == "no_valid_picks":
        llm = FakeLLM(curator=lambda ids: [(999999, "없는 책")])

    with override_clients(llm=llm, embedder=embedder):
        body = auth_client.post(URL, payload(catalog), format="json").json()

    assert body["source"] == "FALLBACK"
    assert body["fallback_reason"] == expected
    assert len(body["items"]) == 3


def test_partial_ai_answer_is_topped_up(auth_client, catalog, index_books):
    index_books()
    llm = FakeLLM(curator=lambda ids: [(ids[0], "딱 한 권만 골랐어요")])
    with override_clients(llm=llm):
        body = auth_client.post(URL, payload(catalog), format="json").json()
    assert body["source"] == "FALLBACK"
    assert body["fallback_reason"] == "partial"
    assert body["items"][0]["reason"] == "딱 한 권만 골랐어요"
    assert len(body["items"]) == 3


def test_no_candidates_left_after_exclusions(auth_client, user, catalog, index_books, fake_llm):
    for book in catalog.novel_books + catalog.science_books:
        ShelfEntryFactory(user=user, book=book)  # every indexed book is already on the shelf
    index_books()
    body = auth_client.post(URL, payload(catalog), format="json").json()
    assert body["source"] == "FALLBACK"
    assert body["fallback_reason"] == "no_candidates"


def test_history_exposes_fallback_reason(auth_client, user, catalog, index_books, fake_llm):
    index_books()
    ai = auth_client.post(URL, payload(catalog), format="json").json()
    with override_clients(llm=FakeLLM(error=AITimeout())):
        fallback = auth_client.post(URL, payload(catalog), format="json").json()
    old = RecommendationLogFactory(user=user, source=RecommendationLog.Source.FALLBACK)

    results = auth_client.get(reverse("recommendations-history")).json()["results"]
    by_id = {entry["id"]: entry for entry in results}

    assert by_id[ai["id"]]["fallback_reason"] is None
    assert by_id[fallback["id"]]["fallback_reason"] == "unavailable"
    assert by_id[old.pk]["fallback_reason"] is None  # written before the reason was stored
    assert "_fallback_reason" not in by_id[fallback["id"]]["params"]
