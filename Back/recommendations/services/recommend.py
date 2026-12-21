"""``POST /recommendations/`` pipeline (spec §4.8).

1. (view) validate input: category id, mood/difficulty codes, extra_request <= 300 chars
2. search query from a template; LLM expansion only when ``extra_request`` is given (cached)
3. embed the query (cached) and search the vectors, preferring the chosen category and
   widening when it has fewer than ``k`` hits
4. drop books the reader already has, other editions and stale ids; keep ``AI_CANDIDATES``
5. the LLM picks 3 with structured output; ids outside the candidates are discarded
6. top up from the popularity fallback; ``source`` is ``FALLBACK`` if any fallback book is used
7. write a ``RecommendationLog`` (latency, prompt version, source, expanded query)

Every AI failure (no key, empty/mismatched vector DB, timeout, API error, unparsable answer)
ends in the fallback. Nothing from an exception reaches the response; the client only gets a
coarse ``fallback_reason`` (see :func:`public_fallback_reason`).
"""

import hashlib
import json
import logging
import re
import time
import unicodedata
from dataclasses import dataclass, field

from django.core.cache import cache

from books.models import Book
from core.utils import collapse_whitespace, truncate

from .. import conf
from ..clients import Embedder, LLMClient, get_embedder, get_llm
from ..datatypes import Pick, RecommendParams
from ..errors import (
    AIError,
    AIServiceError,
    EmbeddingModelMismatch,
    NoCandidates,
    VectorStoreEmpty,
)
from ..models import RecommendationLog
from ..prompts import curator, expansion
from ..retrieval.candidates import (
    normalize_title,
    search_with_category_preference,
    select_candidates,
)
from ..retrieval.vector_store import get_vector_store
from ..schemas import CuratorResult, QueryExpansion
from .context import ReaderContext, load_reader_context
from .fallback import fallback_picks
from .items import rec_items

logger = logging.getLogger(__name__)

DEFAULT_AI_REASON = "요청하신 분위기와 잘 어울리는 책이에요."
_HANGUL_RE = re.compile(r"[가-힣]")
MAX_SEARCH_K = 300


# public ``fallback_reason`` codes (spec §4.8); null when ``source`` is AI
FALLBACK_NOT_CONFIGURED = "not_configured"  # no key / no or empty collection / model mismatch
FALLBACK_UNAVAILABLE = "unavailable"  # timeout, API error, bad answer, unexpected error
FALLBACK_NO_CANDIDATES = "no_candidates"  # nothing left after excluding the reader's books
FALLBACK_PARTIAL = "partial"  # 1-2 valid AI picks, topped up from the fallback
FALLBACK_REASONS = (
    FALLBACK_NOT_CONFIGURED,
    FALLBACK_UNAVAILABLE,
    FALLBACK_NO_CANDIDATES,
    FALLBACK_PARTIAL,
)
#: key under which the public reason is kept in ``RecommendationLog.params`` (no extra column)
LOG_FALLBACK_KEY = "_fallback_reason"

_NOT_CONFIGURED_CODES = {
    "not_configured",
    "vector_store_empty",
    "vector_store_missing",
    "embedding_model_mismatch",
}


def public_fallback_reason(internal: str, *, ai_picks: int = 0, error=None) -> str:
    """Map an internal fallback code onto the public ``fallback_reason``.

    ``not_configured`` means retrying cannot help (fix the server setup); ``unavailable`` means
    it may. An auth error from the provider (bad key) counts as not configured.
    """
    if internal in _NOT_CONFIGURED_CODES:
        return FALLBACK_NOT_CONFIGURED
    if isinstance(error, AIServiceError) and error.is_auth_error:
        return FALLBACK_NOT_CONFIGURED
    if internal == NoCandidates.reason:
        return FALLBACK_NO_CANDIDATES
    if internal == "too_few_picks":
        return FALLBACK_PARTIAL if ai_picks else FALLBACK_UNAVAILABLE
    return FALLBACK_UNAVAILABLE


@dataclass
class RecommendationResult:
    log: RecommendationLog
    items: list[dict]
    fallback_reason: str | None = None


@dataclass
class _Outcome:
    picks: list[Pick] = field(default_factory=list)
    candidates: dict[int, Book] = field(default_factory=dict)
    query_text: str = ""
    prompt_version: str = ""
    fallback_reason: str = ""
    error: AIError | None = None


def cache_key(namespace: str, *parts) -> str:
    raw = json.dumps(parts, ensure_ascii=False, separators=(",", ":"), default=str)
    return f"rec:{namespace}:{hashlib.sha256(raw.encode('utf-8')).hexdigest()}"


def normalize_request(text: str) -> str:
    return collapse_whitespace(unicodedata.normalize("NFKC", text or "")).lower()


def build_query_text(params: RecommendParams) -> str:
    """Retrieval query from fixed phrases (+ the reader's own words)."""
    parts = []
    if params.category_name:
        parts.append(f"분야: {params.category_name}.")
    mood, difficulty = params.mood_option, params.difficulty_option
    parts.append(f"분위기: {mood.label}, {mood.hint}.")
    parts.append(f"난이도: {difficulty.label}, {difficulty.hint} 책.")
    if params.extra_request:
        parts.append(f"요청: {params.extra_request}")
    return " ".join(parts)


def expand_query(llm: LLMClient, params: RecommendParams) -> str:
    """2-3 descriptive sentences for retrieval. Optional: failures return ``""``."""
    key = cache_key(
        "expansion",
        expansion.PROMPT_VERSION,
        llm.model,
        params.category_id,
        params.mood,
        params.difficulty,
        normalize_request(params.extra_request),
    )
    cached = cache.get(key)
    if cached is not None:
        return cached
    try:
        result = llm.parse(
            messages=expansion.build_messages(params),
            schema=QueryExpansion,
            max_tokens=expansion.MAX_TOKENS,
            timeout=conf.short_timeout(),
            retries=0,
        )
    except AIError as exc:
        logger.info("query expansion skipped: %s", exc.reason)
        return ""
    text = truncate(collapse_whitespace(result.description), expansion.MAX_EXPANSION_LENGTH)
    cache.set(key, text, conf.EXPANSION_CACHE_TTL)
    return text


def embed_query(embedder: Embedder, text: str) -> list[float]:
    key = cache_key("query-embedding", embedder.model, text)
    cached = cache.get(key)
    if cached is not None:
        return cached
    vector = embedder.embed([text], timeout=conf.short_timeout())[0]
    cache.set(key, vector, conf.QUERY_EMBEDDING_CACHE_TTL)
    return vector


def clean_reason(reason: str) -> str:
    text = collapse_whitespace(reason)
    if not _HANGUL_RE.search(text):
        return DEFAULT_AI_REASON
    return truncate(text, conf.REASON_MAX_LENGTH)


def whitelist_picks(answer: CuratorResult, candidates: dict[int, Book]) -> list[Pick]:
    """Keep only candidate ids, once each, at most ``RECOMMEND_COUNT``."""
    picks: list[Pick] = []
    seen: set[int] = set()
    for pick in answer.picks:
        if pick.book_id not in candidates or pick.book_id in seen:
            continue
        seen.add(pick.book_id)
        picks.append(Pick(pick.book_id, clean_reason(pick.reason)))
        if len(picks) == conf.RECOMMEND_COUNT:
            break
    return picks


def _run_ai(params: RecommendParams, reader: ReaderContext, outcome: _Outcome) -> None:
    llm = get_llm()
    embedder = get_embedder()
    store = get_vector_store()
    info = store.info()
    if not info.exists or info.count == 0:
        raise VectorStoreEmpty()
    if info.embedding_model != embedder.model:
        raise EmbeddingModelMismatch()

    query = build_query_text(params)
    if params.extra_request:
        expanded = expand_query(llm, params)
        if expanded:
            query = f"{query}\n{expanded}"
    outcome.query_text = query

    vector = embed_query(embedder, query)
    limit = conf.candidate_limit()
    exclude_ids = reader.exclude_ids
    k = min(limit * 3 + len(exclude_ids), MAX_SEARCH_K)
    search = search_with_category_preference(store, vector, category_id=params.category_id, k=k)
    candidates = select_candidates(
        [hit.book_id for hit in search.hits],
        exclude_ids=exclude_ids,
        exclude_title_keys=reader.exclude_title_keys,
        limit=limit,
    )
    if not candidates:
        raise NoCandidates()
    outcome.candidates = {book.pk: book for book in candidates}

    outcome.prompt_version = curator.PROMPT_VERSION
    answer = llm.parse(
        messages=curator.build_messages(params, candidates, reader.profile()),
        schema=CuratorResult,
        max_tokens=curator.MAX_TOKENS,
    )
    outcome.picks = whitelist_picks(answer, outcome.candidates)
    if len(outcome.picks) < conf.RECOMMEND_COUNT:
        outcome.fallback_reason = "too_few_picks"


def recommend(user, params: RecommendParams) -> RecommendationResult:
    started = time.monotonic()
    reader = load_reader_context(user)
    outcome = _Outcome()
    try:
        _run_ai(params, reader, outcome)
    except AIError as exc:
        outcome.fallback_reason = exc.reason
        outcome.error = exc
    except Exception:
        logger.exception("unexpected error in the AI recommendation pipeline")
        outcome.fallback_reason = "unexpected_error"
    if outcome.fallback_reason:
        logger.info("recommendation fallback for user %s: %s", user.pk, outcome.fallback_reason)

    picks = outcome.picks[: conf.RECOMMEND_COUNT]
    source = RecommendationLog.Source.AI
    fallback_reason = None
    if len(picks) < conf.RECOMMEND_COUNT:
        source = RecommendationLog.Source.FALLBACK
        fallback_reason = public_fallback_reason(
            outcome.fallback_reason or "too_few_picks", ai_picks=len(picks), error=outcome.error
        )
        picked_titles = {
            normalize_title(outcome.candidates[pick.book_id].title)
            for pick in picks
            if pick.book_id in outcome.candidates
        }
        picks += fallback_picks(
            category_id=params.category_id,
            exclude_ids=reader.exclude_ids | {pick.book_id for pick in picks},
            exclude_title_keys=reader.exclude_title_keys | picked_titles,
            limit=conf.RECOMMEND_COUNT - len(picks),
        )

    items = rec_items(picks)
    log = RecommendationLog.objects.create(
        user=user,
        params={**params.to_log(), LOG_FALLBACK_KEY: fallback_reason},
        expanded_query=outcome.query_text,
        source=source,
        book_ids=[item["book"].pk for item in items],
        reasons={str(item["book"].pk): item["reason"] for item in items},
        latency_ms=int((time.monotonic() - started) * 1000),
        prompt_version=outcome.prompt_version,
    )
    return RecommendationResult(log=log, items=items, fallback_reason=fallback_reason)
