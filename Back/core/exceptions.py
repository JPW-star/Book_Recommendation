"""Uniform API error responses (spec §1.2).

Every error body has the shape::

    {"code": "validation_error", "message": "사람이 읽을 한국어 메시지", "details": {...} | null}

Views raise :class:`ApiError` for domain errors with their own code
(``invalid_credentials``, ``email_conflict`` ...). Unexpected exceptions are logged with
a traceback and answered with a generic 500 that never contains ``str(exc)``.
"""

import logging
import math

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.serializers import as_serializer_error
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.views import set_rollback

logger = logging.getLogger(__name__)


class ApiError(exceptions.APIException):
    """Domain error with an explicit machine-readable ``code``.

    >>> raise ApiError("email_conflict", "이미 가입된 이메일입니다.", status_code=409)
    """

    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "error"
    default_detail = "요청을 처리할 수 없습니다."

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int | None = None,
        details: dict | None = None,
    ):
        super().__init__(detail=message, code=code)
        if status_code is not None:
            self.status_code = status_code
        self.error_code = code
        self.details = details


class Conflict(ApiError):
    status_code = status.HTTP_409_CONFLICT

    def __init__(
        self, message: str = "이미 존재하거나 충돌하는 요청입니다.", code: str = "conflict"
    ):
        super().__init__(code, message, status_code=status.HTTP_409_CONFLICT)


# code -> default Korean message, used when the exception carries DRF's default English text
DEFAULT_MESSAGES = {
    "validation_error": "입력값을 확인해 주세요.",
    "not_authenticated": "로그인이 필요합니다.",
    "authentication_failed": "인증에 실패했습니다. 다시 로그인해 주세요.",
    "token_not_valid": "인증 정보가 만료되었거나 유효하지 않습니다. 다시 로그인해 주세요.",
    "permission_denied": "권한이 없습니다.",
    "not_found": "요청한 리소스를 찾을 수 없습니다.",
    "method_not_allowed": "허용되지 않은 요청 방식입니다.",
    "not_acceptable": "요청한 응답 형식을 지원하지 않습니다.",
    "unsupported_media_type": "지원하지 않는 요청 형식입니다.",
    "parse_error": "요청 본문을 해석할 수 없습니다.",
    "throttled": "요청이 너무 많습니다. 잠시 후 다시 시도해 주세요.",
    "conflict": "이미 존재하거나 충돌하는 요청입니다.",
    "server_error": "서버 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.",
}

_DRF_CODE_MAP = {
    "invalid": "validation_error",
    "error": "server_error",
    "user_not_found": "authentication_failed",
    "user_inactive": "authentication_failed",
    "no_active_account": "authentication_failed",
    "bad_authorization_header": "authentication_failed",
    "password_changed": "token_not_valid",
}


def _error_body(code: str, message: str, details=None) -> dict:
    return {"code": code, "message": message, "details": details}


def error_response(code: str, message: str, status_code: int, details=None) -> Response:
    """Build an error Response directly (when a view must also touch headers/cookies)."""
    return Response(_error_body(code, message, details), status=status_code)


def _flatten_messages(value) -> list[str]:
    if isinstance(value, dict):
        out: list[str] = []
        for nested in value.values():
            out.extend(_flatten_messages(nested))
        return out
    if isinstance(value, list | tuple):
        out = []
        for item in value:
            out.extend(_flatten_messages(item))
        return out
    return [str(value)]


def _validation_details(detail) -> dict[str, list[str]]:
    if isinstance(detail, dict):
        return {str(field): _flatten_messages(errors) for field, errors in detail.items()}
    return {"non_field_errors": _flatten_messages(detail)}


def _is_unique_violation(exc: IntegrityError) -> bool:
    cause = exc.__cause__
    if getattr(cause, "pgcode", None) == "23505" or getattr(cause, "sqlstate", None) == "23505":
        return True
    text = str(exc).lower()
    return "unique constraint" in text or "duplicate key" in text


def _translate(exc: Exception) -> Exception:
    """Map Django/DB exceptions onto DRF ones before formatting."""
    if isinstance(exc, Http404):
        return exceptions.NotFound()
    if isinstance(exc, DjangoPermissionDenied):
        return exceptions.PermissionDenied()
    if isinstance(exc, DjangoValidationError):
        return exceptions.ValidationError(as_serializer_error(exc))
    if isinstance(exc, IntegrityError) and _is_unique_violation(exc):
        return Conflict()
    return exc


def _code_for(exc: exceptions.APIException) -> str:
    explicit = getattr(exc, "error_code", None)
    if explicit:
        return explicit
    if isinstance(exc, exceptions.ValidationError):
        return "validation_error"
    detail = exc.detail
    code = None
    if isinstance(detail, dict):
        code = detail.get("code")
        code = str(code) if code else None
    elif hasattr(detail, "code"):
        code = detail.code
    code = code or exc.default_code
    return _DRF_CODE_MAP.get(code, code)


# framework errors whose detail is generated from the request (parser internals such as
# "JSON parse error - Expecting property name ...", the client's media type): never echoed
_FIXED_MESSAGE_ERRORS = (exceptions.ParseError, exceptions.UnsupportedMediaType)


def _message_for(exc: exceptions.APIException, code: str) -> str:
    if isinstance(exc, ApiError):
        return str(exc.detail)
    if isinstance(exc, _FIXED_MESSAGE_ERRORS):
        return DEFAULT_MESSAGES.get(code) or DEFAULT_MESSAGES["validation_error"]
    if isinstance(exc, exceptions.Throttled):
        wait = exc.wait
        if wait:
            return f"요청이 너무 많습니다. {math.ceil(wait)}초 후 다시 시도해 주세요."
        return DEFAULT_MESSAGES["throttled"]
    detail = exc.detail
    # a custom message passed by a view (e.g. PermissionDenied("본인만 ...")) wins
    if isinstance(detail, str) and str(detail) != str(exc.default_detail):
        return str(detail)
    return DEFAULT_MESSAGES.get(code) or DEFAULT_MESSAGES["server_error"]


def handler(exc, context):
    """DRF ``EXCEPTION_HANDLER`` producing the spec §1.2 error shape."""
    exc = _translate(exc)
    response = drf_exception_handler(exc, context)

    if response is None:
        view = context.get("view")
        logger.error(
            "Unhandled API error in %s",
            view.__class__.__name__ if view else "unknown view",
            exc_info=(type(exc), exc, exc.__traceback__),
        )
        set_rollback()
        return Response(
            _error_body("server_error", DEFAULT_MESSAGES["server_error"]),
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    if isinstance(exc, exceptions.ValidationError):
        details = _validation_details(exc.detail)
        non_field = details.get("non_field_errors") or []
        if len(details) == 1 and non_field:
            message = non_field[0]
        else:
            message = DEFAULT_MESSAGES["validation_error"]
        response.data = _error_body("validation_error", message, details)
        return response

    code = _code_for(exc)
    details = getattr(exc, "details", None)
    response.data = _error_body(code, _message_for(exc, code), details)
    return response
