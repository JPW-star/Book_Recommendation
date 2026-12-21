"""Chat model client with structured (pydantic) output."""

import logging
from typing import Protocol, TypeVar

import openai
import pydantic

from ..errors import AIParseError, AIServiceError, AITimeout

logger = logging.getLogger(__name__)

SchemaT = TypeVar("SchemaT", bound=pydantic.BaseModel)


class LLMClient(Protocol):
    model: str

    def parse(
        self,
        *,
        messages: list[dict[str, str]],
        schema: type[SchemaT],
        max_tokens: int,
        timeout: float | None = None,
        retries: int | None = None,
    ) -> SchemaT:
        """Return ``schema`` parsed from the model answer, or raise an ``AIError``."""
        ...


def with_request_options(client, timeout: float | None, retries: int | None):
    options = {}
    if timeout is not None:
        options["timeout"] = timeout
    if retries is not None:
        options["max_retries"] = retries
    return client.with_options(**options) if options else client


def map_openai_error(exc: Exception, operation: str):
    """Translate an ``openai`` exception into an ``AIError`` without its message text."""
    status_code = getattr(exc, "status_code", None)
    logger.warning("%s failed: %s (status %s)", operation, type(exc).__name__, status_code)
    if isinstance(exc, openai.APITimeoutError):
        return AITimeout(f"{operation}_timeout")
    return AIServiceError(f"{operation}_error", status_code=status_code)


class OpenAIChatClient:
    def __init__(self, client: openai.OpenAI, model: str):
        self._client = client
        self.model = model

    def parse(
        self,
        *,
        messages: list[dict[str, str]],
        schema: type[SchemaT],
        max_tokens: int,
        timeout: float | None = None,
        retries: int | None = None,
    ) -> SchemaT:
        client = with_request_options(self._client, timeout, retries)
        try:
            completion = client.chat.completions.parse(
                model=self.model,
                messages=messages,
                response_format=schema,
                max_completion_tokens=max_tokens,
            )
        except (
            openai.LengthFinishReasonError,
            openai.ContentFilterFinishReasonError,
            pydantic.ValidationError,
        ) as exc:
            logger.warning("llm answer could not be parsed: %s", type(exc).__name__)
            raise AIParseError("llm_parse_error") from exc
        except openai.OpenAIError as exc:
            raise map_openai_error(exc, "llm") from exc

        choices = completion.choices or []
        message = choices[0].message if choices else None
        parsed = getattr(message, "parsed", None)
        if parsed is None:
            reason = "llm_refusal" if getattr(message, "refusal", None) else "llm_empty"
            logger.warning("llm returned no structured answer (%s)", reason)
            raise AIParseError(reason)
        return parsed
