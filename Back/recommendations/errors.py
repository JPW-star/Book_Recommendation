"""Failures inside the AI pipeline.

Every :class:`AIError` degrades to the popularity fallback; none of them ever reaches the
client. ``reason`` is a short machine code that is safe to log. Upstream error text (which
can echo part of an API key, a prompt or a stack trace) is never put into these exceptions.
"""


class AIError(Exception):
    reason = "ai_error"

    def __init__(self, reason: str | None = None, *, status_code: int | None = None):
        if reason:
            self.reason = reason
        self.status_code = status_code
        super().__init__(self.reason)


class AINotConfigured(AIError):
    """No API key configured (or a test disabled the client)."""

    reason = "not_configured"


class AITimeout(AIError):
    reason = "timeout"


class AIServiceError(AIError):
    """The provider answered with an error or could not be reached."""

    reason = "service_error"

    @property
    def is_auth_error(self) -> bool:
        return self.status_code in {401, 403}


class AIParseError(AIError):
    """The model answer did not match the expected structure."""

    reason = "parse_error"


class VectorStoreError(AIError):
    reason = "vector_store_error"


class VectorStoreEmpty(VectorStoreError):
    reason = "vector_store_empty"


class EmbeddingModelMismatch(VectorStoreError):
    """The collection was built with another embedding model than the configured one."""

    reason = "embedding_model_mismatch"


class NoCandidates(AIError):
    reason = "no_candidates"
