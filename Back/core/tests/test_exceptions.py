import pytest
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404
from rest_framework import exceptions

from core.exceptions import ApiError, Conflict, handler

CTX = {"view": None}


def body(exc):
    response = handler(exc, CTX)
    return response.status_code, response.data


def test_validation_error_dict():
    status, data = body(exceptions.ValidationError({"title": ["필수 항목입니다."]}))
    assert status == 400
    assert data == {
        "code": "validation_error",
        "message": "입력값을 확인해 주세요.",
        "details": {"title": ["필수 항목입니다."]},
    }


def test_validation_error_non_field_uses_message():
    status, data = body(exceptions.ValidationError("자기 자신은 팔로우할 수 없습니다."))
    assert status == 400
    assert data["message"] == "자기 자신은 팔로우할 수 없습니다."
    assert data["details"] == {"non_field_errors": ["자기 자신은 팔로우할 수 없습니다."]}


def test_nested_validation_errors_are_flattened():
    _, data = body(exceptions.ValidationError({"items": [{"id": ["잘못됨"]}, {}]}))
    assert data["details"] == {"items": ["잘못됨"]}


def test_django_validation_error():
    status, data = body(DjangoValidationError({"email": ["중복"]}))
    assert status == 400
    assert data["details"] == {"email": ["중복"]}


@pytest.mark.parametrize(
    ("exc", "status", "code"),
    [
        (Http404(), 404, "not_found"),
        (exceptions.NotFound(), 404, "not_found"),
        (DjangoPermissionDenied(), 403, "permission_denied"),
        (exceptions.PermissionDenied(), 403, "permission_denied"),
        (exceptions.NotAuthenticated(), 401, "not_authenticated"),
        (exceptions.MethodNotAllowed("PUT"), 405, "method_not_allowed"),
        (exceptions.Throttled(wait=3), 429, "throttled"),
    ],
)
def test_standard_errors(exc, status, code):
    got_status, data = body(exc)
    assert got_status == status
    assert data["code"] == code
    assert data["message"]
    assert data["details"] is None


def test_korean_default_messages():
    assert body(exceptions.NotFound())[1]["message"] == "요청한 리소스를 찾을 수 없습니다."
    assert body(exceptions.Throttled(wait=2.2))[1]["message"].startswith(
        "요청이 너무 많습니다. 3초"
    )


def test_custom_permission_message_is_kept():
    _, data = body(exceptions.PermissionDenied("본인 글만 수정할 수 있습니다."))
    assert data == {
        "code": "permission_denied",
        "message": "본인 글만 수정할 수 있습니다.",
        "details": None,
    }


def test_api_error_carries_code_and_status():
    status, data = body(ApiError("email_conflict", "이미 가입된 이메일입니다.", status_code=409))
    assert status == 409
    assert data == {
        "code": "email_conflict",
        "message": "이미 가입된 이메일입니다.",
        "details": None,
    }


def test_api_error_details():
    _, data = body(ApiError("x", "y", details={"a": 1}))
    assert data["details"] == {"a": 1}


def test_conflict_default():
    status, data = body(Conflict())
    assert status == 409
    assert data["code"] == "conflict"


def test_unique_integrity_error_becomes_409():
    status, data = body(IntegrityError("UNIQUE constraint failed: threads_threadlike.user_id"))
    assert status == 409
    assert data["code"] == "conflict"
    assert "UNIQUE" not in data["message"]


def test_other_integrity_error_is_500_without_leaking():
    status, data = body(IntegrityError("NOT NULL constraint failed: secret_table.col"))
    assert status == 500
    assert data == {
        "code": "server_error",
        "message": "서버 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.",
        "details": None,
    }


def test_unexpected_exception_is_500_without_leaking():
    status, data = body(RuntimeError("password=hunter2 in stack"))
    assert status == 500
    assert "hunter2" not in str(data)
    assert data["code"] == "server_error"


@pytest.mark.django_db
def test_real_endpoint_uses_error_shape(api_client):
    response = api_client.get("/api/v1/users/me/")
    assert response.status_code == 401
    assert response.json() == {
        "code": "not_authenticated",
        "message": "로그인이 필요합니다.",
        "details": None,
    }


def test_parse_error_does_not_leak_parser_internals(api_client):
    response = api_client.post(
        "/api/v1/auth/login/", data="{bad json", content_type="application/json"
    )
    assert response.status_code == 400
    assert response.json() == {
        "code": "parse_error",
        "message": "요청 본문을 해석할 수 없습니다.",
        "details": None,
    }


def test_unsupported_media_type_does_not_echo_the_content_type():
    _, data = body(exceptions.UnsupportedMediaType("text/<script>"))
    assert data["code"] == "unsupported_media_type"
    assert data["message"] == "지원하지 않는 요청 형식입니다."
