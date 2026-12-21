"""AI recommendation configuration: ``settings.AI_*`` accessors and the fixed option lists.

Option ``value`` s are stable codes stored in ``RecommendationLog.params``; ``label`` is what the
UI shows and ``hint`` is the fixed phrase used in search queries and prompts. User-typed text
never comes from here.
"""

from dataclasses import dataclass
from pathlib import Path

from django.conf import settings


@dataclass(frozen=True)
class Option:
    value: str
    label: str
    hint: str


MOODS: tuple[Option, ...] = (
    Option("calm", "잔잔한", "잔잔하고 차분한 분위기"),
    Option("warm", "따뜻한", "마음이 따뜻해지는 분위기"),
    Option("healing", "힐링되는", "지친 마음을 위로하고 치유하는 분위기"),
    Option("cheerful", "유쾌한", "유머러스하고 경쾌한 분위기"),
    Option("melancholy", "우울한", "쓸쓸하고 우울한 정서"),
    Option("realistic", "현실적인", "현실을 사실적으로 그리는 분위기"),
    Option("solitary", "고독한", "고독과 내면을 들여다보는 분위기"),
    Option("tragic", "비극적인", "비극적이고 먹먹한 분위기"),
    Option("intense", "강렬한", "강렬하고 압도적인 분위기"),
    Option("suspense", "긴장감 있는", "손에 땀을 쥐는 긴장감"),
    Option("immersive", "몰입되는", "한번 펼치면 멈출 수 없는 몰입감"),
    Option("dark", "어두운", "어둡고 묵직한 분위기"),
    Option("dreamy", "몽환적인", "몽환적이고 신비로운 분위기"),
    Option("philosophical", "철학적인", "삶과 존재에 대한 철학적 질문"),
    Option("reflective", "사색적인", "조용히 생각에 잠기게 하는 사색적인 분위기"),
    Option("romantic", "로맨틱한", "설레는 사랑 이야기"),
)

DIFFICULTIES: tuple[Option, ...] = (
    Option("light", "가볍게 읽기", "부담 없이 가볍게 읽히는"),
    Option("easy", "편하게 읽기", "쉽고 편하게 읽을 수 있는"),
    Option("normal", "일반 독서", "적당한 깊이의"),
    Option("focused", "집중 독서", "집중해서 읽어야 하는 밀도 있는"),
    Option("challenging", "도전 독서", "깊이 있고 도전적인"),
)

MOOD_BY_VALUE = {option.value: option for option in MOODS}
DIFFICULTY_BY_VALUE = {option.value: option for option in DIFFICULTIES}

EXTRA_REQUEST_MAX_LENGTH = 300
REASON_MAX_LENGTH = 200

RECOMMEND_COUNT = 3
FOR_YOU_LIMIT = 12
SIMILAR_LIMIT = 8

# Cache TTLs (seconds)
EXPANSION_CACHE_TTL = 60 * 60 * 24
QUERY_EMBEDDING_CACHE_TTL = 60 * 60 * 24
FOR_YOU_CACHE_TTL = 60 * 10
SIMILAR_CACHE_TTL = 60 * 60
SIMILAR_FALLBACK_CACHE_TTL = 60 * 10
SIMILAR_HTTP_MAX_AGE = 60 * 5

# Optional calls (query expansion, query embedding) get a shorter budget and no retries.
SHORT_TIMEOUT_CAP = 10.0


def api_key() -> str:
    return settings.AI_OPENAI_API_KEY or ""


def api_configured() -> bool:
    return bool(api_key())


def base_url() -> str | None:
    return settings.AI_OPENAI_BASE_URL or None


def chat_model() -> str:
    return settings.AI_CHAT_MODEL


def embedding_model() -> str:
    return settings.AI_EMBEDDING_MODEL


def timeout() -> float:
    return float(settings.AI_TIMEOUT)


def short_timeout() -> float:
    return min(timeout(), SHORT_TIMEOUT_CAP)


def max_retries() -> int:
    return int(settings.AI_MAX_RETRIES)


def candidate_limit() -> int:
    return max(int(settings.AI_CANDIDATES), RECOMMEND_COUNT)


def vector_dir() -> Path:
    return Path(settings.AI_VECTOR_DIR)


def collection_name() -> str:
    return settings.AI_COLLECTION
