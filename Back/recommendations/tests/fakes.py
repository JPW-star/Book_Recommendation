"""Deterministic stand-ins for the LLM and embedding clients (no network, no API key)."""

import hashlib
import json
import math
import re
from collections.abc import Callable
from types import SimpleNamespace

from recommendations.errors import AIServiceError
from recommendations.schemas import CuratorPick, CuratorResult, QueryExpansion

_TOKEN_RE = re.compile(r"[0-9a-z가-힣]+")
_CANDIDATES_RE = re.compile(r"<candidates>\n(.*?)\n</candidates>", re.DOTALL)


def candidate_ids(messages: list[dict]) -> list[int]:
    """Book ids listed in the ``<candidates>`` block of a curator prompt, in order."""
    match = _CANDIDATES_RE.search(messages[-1]["content"])
    if not match:
        return []
    return [json.loads(line)["book_id"] for line in match.group(1).splitlines() if line]


class FakeEmbedder:
    """Bag-of-words hashing embedder: texts sharing words get similar vectors."""

    def __init__(
        self,
        model: str = "fake-embedding-v1",
        dim: int = 64,
        *,
        error: Exception | None = None,
        fail_on_calls: set[int] | None = None,
    ):
        self.model = model
        self.dim = dim
        self.error = error
        self.fail_on_calls = set(fail_on_calls or ())
        self.calls: list[list[str]] = []

    def vector(self, text: str) -> list[float]:
        values = [0.0] * self.dim
        for token in _TOKEN_RE.findall(text.lower()):
            index = int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dim
            values[index] += 1.0
        norm = math.sqrt(sum(v * v for v in values))
        if not norm:
            values[0] = 1.0
            return values
        return [v / norm for v in values]

    def embed(self, texts, *, timeout=None, retries=None) -> list[list[float]]:
        texts = list(texts)
        self.calls.append(texts)
        if self.error is not None:
            raise self.error
        if len(self.calls) in self.fail_on_calls:
            raise AIServiceError("embedding_error", status_code=500)
        return [self.vector(text) for text in texts]


class FakeLLM:
    """Answers ``QueryExpansion`` and ``CuratorResult`` requests.

    By default the curator picks the first three candidates. Pass ``curator`` (a function
    ``candidate_ids -> list[(book_id, reason)]``) to script the answer, or ``error`` to raise.
    """

    model = "fake-chat-v1"

    def __init__(
        self,
        *,
        curator: Callable[[list[int]], list[tuple[int, str]]] | None = None,
        expansion: str = "우주와 별을 다루는 따뜻한 과학 이야기",
        error: Exception | None = None,
    ):
        self.curator = curator
        self.expansion = expansion
        self.error = error
        self.calls: list[SimpleNamespace] = []

    def parse(self, *, messages, schema, max_tokens, timeout=None, retries=None):
        self.calls.append(
            SimpleNamespace(messages=messages, schema=schema, timeout=timeout, retries=retries)
        )
        if self.error is not None:
            raise self.error
        if schema is QueryExpansion:
            return QueryExpansion(description=self.expansion)
        if schema is CuratorResult:
            ids = candidate_ids(messages)
            if self.curator is not None:
                picks = self.curator(ids)
            else:
                picks = [(book_id, f"추천 이유 {book_id}") for book_id in ids[:3]]
            return CuratorResult(
                picks=[CuratorPick(book_id=book_id, reason=reason) for book_id, reason in picks]
            )
        raise AssertionError(f"unexpected schema {schema}")

    def calls_for(self, schema) -> list[SimpleNamespace]:
        return [call for call in self.calls if call.schema is schema]

    @property
    def curator_calls(self) -> list[SimpleNamespace]:
        return self.calls_for(CuratorResult)

    @property
    def expansion_calls(self) -> list[SimpleNamespace]:
        return self.calls_for(QueryExpansion)
