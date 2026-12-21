"""Text embedding client."""

from collections.abc import Sequence
from typing import Protocol

import openai

from ..errors import AIParseError
from .llm import map_openai_error, with_request_options


class Embedder(Protocol):
    model: str

    def embed(
        self,
        texts: Sequence[str],
        *,
        timeout: float | None = None,
        retries: int | None = None,
    ) -> list[list[float]]:
        """One vector per text, in input order, or raise an ``AIError``."""
        ...


class OpenAIEmbedder:
    def __init__(self, client: openai.OpenAI, model: str):
        self._client = client
        self.model = model

    def embed(
        self,
        texts: Sequence[str],
        *,
        timeout: float | None = None,
        retries: int | None = None,
    ) -> list[list[float]]:
        texts = list(texts)
        if not texts:
            return []
        client = with_request_options(self._client, timeout, retries)
        try:
            response = client.embeddings.create(model=self.model, input=texts)
        except openai.OpenAIError as exc:
            raise map_openai_error(exc, "embedding") from exc

        data = sorted(response.data or [], key=lambda item: item.index)
        vectors = [list(item.embedding) for item in data]
        if len(vectors) != len(texts):
            raise AIParseError("embedding_count_mismatch")
        return vectors
