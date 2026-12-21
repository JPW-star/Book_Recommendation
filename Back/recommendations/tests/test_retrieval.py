import pytest

from recommendations.errors import VectorStoreError
from recommendations.retrieval.candidates import (
    CATEGORY_BOOST,
    dedupe_by_title,
    normalize_title,
    search_with_category_preference,
)
from recommendations.retrieval.vector_store import VectorStore


@pytest.mark.parametrize(
    ("left", "right"),
    [
        ("아몬드", "아몬드 (양장)"),
        ("아몬드", "아몬드(리커버 특별판)"),
        ("아몬드", "아몬드 - 손원평 장편소설"),
        ("아몬드", "[큰글자책] 아몬드"),
        ("Harry Potter", "harry  potter (Edition)"),
        ("코스모스", "코스모스 개정판"),
        ("ＡＢＣ", "abc"),
    ],
)
def test_editions_share_a_title_key(left, right):
    assert normalize_title(left) == normalize_title(right)


@pytest.mark.parametrize(
    ("left", "right"),
    [("토지 1", "토지 2"), ("아몬드", "아몬드 나무"), ("1984", "1985")],
)
def test_different_books_keep_different_keys(left, right):
    assert normalize_title(left) != normalize_title(right)


def test_title_made_only_of_brackets_is_not_empty():
    assert normalize_title("『어린 왕자』") == "어린왕자"


def test_dedupe_keeps_first_and_respects_seen():
    seen = {normalize_title("코스모스")}
    titles = ["아몬드", "아몬드 (양장)", "코스모스 (개정판)", "토지 1"]
    assert dedupe_by_title(titles, str, seen=seen) == ["아몬드", "토지 1"]


@pytest.fixture
def store(vector_store):
    vector_store.ensure_collection(embedding_model="manual", dimension=3)
    vector_store.upsert(
        [1, 2, 3, 4],
        [[1.0, 0.0, 0.0], [0.9, 0.1, 0.0], [0.8, 0.2, 0.0], [0.0, 1.0, 0.0]],
        [
            {"category_id": 20},
            {"category_id": 20},
            {"category_id": 10},
            {"category_id": 10},
        ],
    )
    return vector_store


def test_category_hits_are_boosted_and_search_widens(store):
    result = search_with_category_preference(store, [1.0, 0.0, 0.0], category_id=10, k=3)
    assert result.widened is True
    ranked = [hit.book_id for hit in result.hits]
    # book 3 (category 10) outranks closer books of category 20 thanks to the boost
    assert ranked[0] == 3
    assert set(ranked) == {1, 2, 3, 4}
    boosted = next(hit for hit in result.hits if hit.book_id == 3)
    assert boosted.same_category is True
    assert boosted.score == pytest.approx(0.8 / 0.68**0.5 + CATEGORY_BOOST, abs=1e-3)


def test_no_widening_when_category_has_enough(store):
    result = search_with_category_preference(store, [1.0, 0.0, 0.0], category_id=10, k=2)
    assert result.widened is False
    assert {hit.book_id for hit in result.hits} == {3, 4}


def test_store_info_and_embeddings(store):
    info = store.info()
    assert (info.exists, info.count, info.embedding_model, info.dimension) == (
        True,
        4,
        "manual",
        3,
    )
    vectors = store.get_embeddings([1, 99])
    assert list(vectors) == [1]
    assert list(vectors[1]) == [1.0, 0.0, 0.0]


def test_missing_collection_reports_not_existing(vector_store):
    assert vector_store.info().exists is False
    assert vector_store.query([1.0, 0.0], n=3) == []
    assert vector_store.get_embeddings([1]) == {}


def test_persistent_store_never_creates_directories_on_read(tmp_path):
    path = tmp_path / "vectors"
    store = VectorStore.persistent(path, "books-test")
    assert store.info().exists is False
    assert store.get_embeddings([1]) == {}
    assert not path.exists()


def test_chroma_errors_become_vector_store_errors(store):
    with pytest.raises(VectorStoreError):
        store.query([1.0, 0.0], n=3)  # wrong dimension
