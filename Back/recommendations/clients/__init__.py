"""Process-wide AI clients (spec §4.8: singletons, swapped for fakes in tests).

``get_llm()`` / ``get_embedder()`` build one shared ``openai.OpenAI`` client on first use with
``timeout=settings.AI_TIMEOUT`` and ``max_retries=settings.AI_MAX_RETRIES``. Without an API key
they raise :class:`~recommendations.errors.AINotConfigured` (callers fall back).

Tests use ``override_clients(llm=FakeLLM(), embedder=FakeEmbedder())``; passing ``None``
simulates a missing key.
"""

import threading
from collections.abc import Iterator
from contextlib import contextmanager

import openai

from .. import conf
from ..errors import AINotConfigured
from .embeddings import Embedder, OpenAIEmbedder
from .llm import LLMClient, OpenAIChatClient

__all__ = [
    "Embedder",
    "LLMClient",
    "get_embedder",
    "get_llm",
    "override_clients",
    "reset_clients",
]

_UNSET = object()
_lock = threading.Lock()
_openai_client: openai.OpenAI | None = None
_llm: LLMClient | None = None
_embedder: Embedder | None = None
_overrides: dict[str, object] = {}


def _get_openai() -> openai.OpenAI:
    global _openai_client
    if not conf.api_configured():
        raise AINotConfigured()
    if _openai_client is None:
        with _lock:
            if _openai_client is None:
                _openai_client = openai.OpenAI(
                    api_key=conf.api_key(),
                    base_url=conf.base_url(),
                    timeout=conf.timeout(),
                    max_retries=conf.max_retries(),
                )
    return _openai_client


def _overridden(name: str):
    value = _overrides[name]
    if value is None:
        raise AINotConfigured()
    return value


def get_llm() -> LLMClient:
    global _llm
    if "llm" in _overrides:
        return _overridden("llm")
    if _llm is None:
        client = _get_openai()
        with _lock:
            if _llm is None:
                _llm = OpenAIChatClient(client, conf.chat_model())
    return _llm


def get_embedder() -> Embedder:
    global _embedder
    if "embedder" in _overrides:
        return _overridden("embedder")
    if _embedder is None:
        client = _get_openai()
        with _lock:
            if _embedder is None:
                _embedder = OpenAIEmbedder(client, conf.embedding_model())
    return _embedder


def reset_clients() -> None:
    """Drop cached clients (e.g. after AI_* settings changed)."""
    global _openai_client, _llm, _embedder
    with _lock:
        _openai_client = None
        _llm = None
        _embedder = None


@contextmanager
def override_clients(*, llm=_UNSET, embedder=_UNSET) -> Iterator[None]:
    """Temporarily replace the clients. ``None`` means "not configured"."""
    previous = dict(_overrides)
    if llm is not _UNSET:
        _overrides["llm"] = llm
    if embedder is not _UNSET:
        _overrides["embedder"] = embedder
    try:
        yield
    finally:
        _overrides.clear()
        _overrides.update(previous)
