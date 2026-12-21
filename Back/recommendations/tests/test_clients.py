"""Client wrappers, exercised with stub SDK objects (never the network)."""

from types import SimpleNamespace

import httpx
import openai
import pytest

from recommendations import clients
from recommendations.clients.embeddings import OpenAIEmbedder
from recommendations.clients.llm import OpenAIChatClient
from recommendations.errors import AINotConfigured, AIParseError, AIServiceError, AITimeout
from recommendations.schemas import CuratorPick, CuratorResult

_REQUEST = httpx.Request("POST", "https://example.invalid/v1/chat/completions")


class StubSDK:
    """Mimics the bits of ``openai.OpenAI`` the wrappers use."""

    def __init__(self, *, parse=None, create=None):
        self.options = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(parse=parse))
        self.embeddings = SimpleNamespace(create=create)

    def with_options(self, **options):
        self.options.append(options)
        return self


def raising(exc):
    def _raise(**kwargs):
        raise exc

    return _raise


def completion(parsed=None, refusal=None):
    message = SimpleNamespace(parsed=parsed, refusal=refusal)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


@pytest.fixture
def no_overrides(monkeypatch):
    monkeypatch.setattr(clients, "_overrides", {})
    clients.reset_clients()
    yield
    clients.reset_clients()


# ---------------------------------------------------------------------------
# singletons
# ---------------------------------------------------------------------------
def test_without_key_clients_are_not_configured(no_overrides, settings):
    settings.AI_OPENAI_API_KEY = ""
    with pytest.raises(AINotConfigured):
        clients.get_llm()
    with pytest.raises(AINotConfigured):
        clients.get_embedder()


def test_clients_are_singletons_with_timeout_and_retries(no_overrides, settings):
    settings.AI_OPENAI_API_KEY = "sk-test-not-real"
    settings.AI_OPENAI_BASE_URL = "https://proxy.example.invalid/v1"
    settings.AI_TIMEOUT = 7
    settings.AI_MAX_RETRIES = 1

    llm = clients.get_llm()
    embedder = clients.get_embedder()

    assert clients.get_llm() is llm
    assert clients.get_embedder() is embedder
    assert llm.model == settings.AI_CHAT_MODEL
    assert embedder.model == settings.AI_EMBEDDING_MODEL
    sdk = llm._client
    assert sdk is embedder._client
    assert sdk.timeout == 7
    assert sdk.max_retries == 1
    assert str(sdk.base_url).startswith("https://proxy.example.invalid/v1")


def test_override_none_means_not_configured():
    with clients.override_clients(llm=None), pytest.raises(AINotConfigured):
        clients.get_llm()


# ---------------------------------------------------------------------------
# chat
# ---------------------------------------------------------------------------
def test_chat_returns_parsed_and_passes_options():
    expected = CuratorResult(picks=[CuratorPick(book_id=1, reason="좋아요")])
    calls = []

    def parse(**kwargs):
        calls.append(kwargs)
        return completion(parsed=expected)

    sdk = StubSDK(parse=parse)
    llm = OpenAIChatClient(sdk, "gpt-test")
    result = llm.parse(messages=[], schema=CuratorResult, max_tokens=10, timeout=3, retries=0)

    assert result is expected
    assert sdk.options == [{"timeout": 3, "max_retries": 0}]
    assert calls[0]["response_format"] is CuratorResult
    assert calls[0]["model"] == "gpt-test"
    assert calls[0]["max_completion_tokens"] == 10


@pytest.mark.parametrize(
    ("exc", "expected"),
    [
        (openai.APITimeoutError(request=_REQUEST), AITimeout),
        (openai.APIConnectionError(request=_REQUEST), AIServiceError),
        (
            openai.InternalServerError(
                "upstream said sk-secret-123",
                response=httpx.Response(500, request=_REQUEST),
                body=None,
            ),
            AIServiceError,
        ),
        (
            openai.AuthenticationError(
                "Incorrect API key provided: sk-secret-123",
                response=httpx.Response(401, request=_REQUEST),
                body=None,
            ),
            AIServiceError,
        ),
    ],
)
def test_chat_maps_sdk_errors_without_their_text(exc, expected):
    llm = OpenAIChatClient(StubSDK(parse=raising(exc)), "gpt-test")
    with pytest.raises(expected) as excinfo:
        llm.parse(messages=[], schema=CuratorResult, max_tokens=10)
    assert "sk-secret" not in str(excinfo.value)
    if isinstance(exc, openai.APIStatusError):
        assert excinfo.value.status_code == exc.status_code


def test_chat_validation_error_is_a_parse_error():
    try:
        CuratorResult.model_validate({"picks": "nope"})
    except Exception as validation_error:  # pydantic.ValidationError
        exc = validation_error
    llm = OpenAIChatClient(StubSDK(parse=raising(exc)), "gpt-test")
    with pytest.raises(AIParseError):
        llm.parse(messages=[], schema=CuratorResult, max_tokens=10)


@pytest.mark.parametrize("refusal", [None, "I can't help with that"])
def test_chat_without_parsed_answer_is_a_parse_error(refusal):
    llm = OpenAIChatClient(StubSDK(parse=lambda **kw: completion(refusal=refusal)), "gpt-test")
    with pytest.raises(AIParseError):
        llm.parse(messages=[], schema=CuratorResult, max_tokens=10)


# ---------------------------------------------------------------------------
# embeddings
# ---------------------------------------------------------------------------
def test_embeddings_are_returned_in_input_order():
    data = [
        SimpleNamespace(index=1, embedding=[0.0, 1.0]),
        SimpleNamespace(index=0, embedding=[1.0, 0.0]),
    ]
    sdk = StubSDK(create=lambda **kw: SimpleNamespace(data=data))
    vectors = OpenAIEmbedder(sdk, "emb-test").embed(["a", "b"])
    assert vectors == [[1.0, 0.0], [0.0, 1.0]]
    assert OpenAIEmbedder(sdk, "emb-test").embed([]) == []


def test_embedding_count_mismatch_is_a_parse_error():
    sdk = StubSDK(create=lambda **kw: SimpleNamespace(data=[]))
    with pytest.raises(AIParseError):
        OpenAIEmbedder(sdk, "emb-test").embed(["a"])


def test_embedding_timeout():
    sdk = StubSDK(create=raising(openai.APITimeoutError(request=_REQUEST)))
    with pytest.raises(AITimeout):
        OpenAIEmbedder(sdk, "emb-test").embed(["a"], timeout=1)
    assert sdk.options == [{"timeout": 1}]
