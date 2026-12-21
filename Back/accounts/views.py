"""Auth (spec §4.2) and /users/ (spec §4.3) endpoints.

``/users/<username>/threads/`` and ``/shelf/`` live in the threads / books apps.
"""

import logging

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.utils.cache import patch_cache_control
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.exceptions import ApiError, error_response
from core.throttles import LoginFailureThrottle, LoginRateThrottle, RegisterRateThrottle
from gamification.services import record_attendance

from . import google
from .models import User
from .selectors import (
    followers_count,
    followers_queryset,
    followings_queryset,
    get_active_user_or_404,
    get_me,
    public_profile_queryset,
    ranking_queryset,
    user_stats,
)
from .serializers import (
    AccountDeleteSerializer,
    FollowStateSerializer,
    FollowUserSerializer,
    GoogleLoginSerializer,
    LoginSerializer,
    MeSerializer,
    MeUpdateSerializer,
    PasswordChangeSerializer,
    RankingUserSerializer,
    RegisterSerializer,
    StatsQuerySerializer,
    UserPublicSerializer,
    UserStatsSerializer,
)
from .services import (
    change_password,
    delete_account,
    follow_user,
    google_sign_in,
    unfollow_user,
)
from .tokens import (
    RefreshFailed,
    blacklist_refresh,
    clear_refresh_cookie,
    get_refresh_cookie,
    issue_tokens,
    rotate_refresh,
    set_refresh_cookie,
)

logger = logging.getLogger(__name__)

_AuthOut = inline_serializer(
    "AuthOut", fields={"access": serializers.CharField(), "user": MeSerializer()}
)
_AccessOut = inline_serializer("AccessOut", fields={"access": serializers.CharField()})


def _signed_in_response(user: User, *, status_code: int = 200, extra: dict | None = None):
    """``{access, user: Me, ...extra}`` + refresh cookie."""
    pair = issue_tokens(user)
    body = {"access": pair.access, "user": MeSerializer(get_me(user)).data, **(extra or {})}
    response = Response(body, status=status_code)
    set_refresh_cookie(response, pair.refresh)
    return response


def _mark_signed_in(user: User) -> None:
    update_last_login(None, user)
    record_attendance(user)


class _PublicAuthView(APIView):
    """Auth endpoints ignore Authorization headers (an expired access token must not block)."""

    authentication_classes: list = []
    permission_classes = [AllowAny]


class RegisterView(_PublicAuthView):
    throttle_classes = [RegisterRateThrottle]

    @extend_schema(request=RegisterSerializer, responses={201: _AuthOut})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        _mark_signed_in(user)
        return _signed_in_response(user, status_code=status.HTTP_201_CREATED)


class LoginView(_PublicAuthView):
    """Per-IP ``login`` throttle plus a per-username budget of failed attempts."""

    throttle_classes = [LoginRateThrottle]

    @extend_schema(
        request=LoginSerializer,
        responses={
            200: _AuthOut,
            401: OpenApiResponse(description="invalid_credentials"),
            429: OpenApiResponse(description="throttled (IP 또는 아이디별 로그인 실패 한도)"),
        },
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data["username"].strip()
        failures = LoginFailureThrottle(username)
        if not failures.allow_request(request, self):
            self.throttled(request, failures.wait())
        # usernames are unique case-insensitively, so accept any casing
        canonical = (
            User.objects.filter(username__iexact=username)
            .values_list("username", flat=True)
            .first()
        )
        user = authenticate(
            request,
            username=canonical or username,
            password=serializer.validated_data["password"],
        )
        if user is None:  # the reserved attempt stays counted as a failure
            raise ApiError(
                "invalid_credentials",
                "아이디 또는 비밀번호가 올바르지 않습니다.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )
        failures.release()
        _mark_signed_in(user)
        return _signed_in_response(user)


class TokenRefreshView(_PublicAuthView):
    @extend_schema(request=None, responses={200: _AccessOut, 401: OpenApiResponse()})
    def post(self, request):
        try:
            _user, pair = rotate_refresh(get_refresh_cookie(request))
        except RefreshFailed as exc:
            response = error_response(
                "token_not_valid",
                "로그인이 만료되었습니다. 다시 로그인해 주세요.",
                status.HTTP_401_UNAUTHORIZED,
            )
            # an already-rotated token keeps the cookie: a concurrent refresh may have just set
            # a newer one in the browser, and deleting it would log every tab out
            if exc.clear_cookie:
                clear_refresh_cookie(response)
            return response
        response = Response({"access": pair.access})
        set_refresh_cookie(response, pair.refresh)
        return response


class LogoutView(_PublicAuthView):
    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        blacklist_refresh(get_refresh_cookie(request))
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_refresh_cookie(response)
        return response


class GoogleLoginView(_PublicAuthView):
    throttle_classes = [LoginRateThrottle]

    @extend_schema(
        request=GoogleLoginSerializer,
        responses={
            200: inline_serializer(
                "GoogleAuthOut",
                fields={
                    "access": serializers.CharField(),
                    "user": MeSerializer(),
                    "created": serializers.BooleanField(),
                },
            ),
            400: OpenApiResponse(description="invalid_google_token"),
            409: OpenApiResponse(description="email_conflict"),
        },
    )
    def post(self, request):
        serializer = GoogleLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            identity = google.verify_credential(serializer.validated_data["credential"])
        except google.InvalidGoogleToken as exc:
            raise ApiError("invalid_google_token", "구글 인증 정보가 유효하지 않습니다.") from exc
        except google.GoogleNotConfigured as exc:
            raise ApiError(
                "google_login_disabled",
                "구글 로그인이 설정되지 않았습니다.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            ) from exc
        except google.GoogleUnavailable as exc:
            raise ApiError(
                "google_unavailable",
                "구글 인증 서버에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            ) from exc

        user, created = google_sign_in(identity)
        _mark_signed_in(user)
        return _signed_in_response(user, extra={"created": created})


class AuthConfigView(_PublicAuthView):
    """GET /auth/config/ — public sign-in settings for the frontend.

    ``google_client_id`` is null when Google sign-in is not configured on the server (the
    frontend hides the Google button then). A client id is public, not a secret. Not throttled
    (a constant answer, cacheable for 5 minutes) so it never eats the anon budget.
    """

    throttle_classes: list = []
    CACHE_SECONDS = 300

    @extend_schema(
        responses=inline_serializer(
            "AuthConfig",
            fields={
                "google_client_id": serializers.CharField(
                    allow_null=True, help_text="구글 OAuth client ID. 설정되지 않았으면 null"
                )
            },
        )
    )
    def get(self, request):
        response = Response({"google_client_id": settings.GOOGLE_CLIENT_ID or None})
        patch_cache_control(response, public=True, max_age=self.CACHE_SECONDS)
        return response


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=PasswordChangeSerializer, responses={204: None})
    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        change_password(request.user, serializer.validated_data["new_password1"])
        # every other session is logged out; keep this one alive with a fresh refresh cookie
        response = Response(status=status.HTTP_204_NO_CONTENT)
        set_refresh_cookie(response, issue_tokens(request.user).refresh)
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=MeSerializer)
    def get(self, request):
        record_attendance(request.user)
        return Response(MeSerializer(get_me(request.user)).data)

    @extend_schema(request=MeUpdateSerializer, responses=MeSerializer)
    def patch(self, request):
        serializer = MeUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(MeSerializer(get_me(request.user)).data)

    @extend_schema(request=AccountDeleteSerializer, responses={204: None})
    def delete(self, request):
        serializer = AccountDeleteSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        logger.info("user %s deleted their account", request.user.pk)
        delete_account(request.user)
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_refresh_cookie(response)
        return response


# ---------------------------------------------------------------------------
# public user pages
# ---------------------------------------------------------------------------
_NOT_FOUND = OpenApiResponse(description="not_found — 없는 사용자이거나 비활성 계정")


class RankingView(generics.ListAPIView):
    """GET /users/ranking/ — reputation desc (ties: earlier sign-up first)."""

    permission_classes = [AllowAny]
    serializer_class = RankingUserSerializer
    queryset = User.objects.none()  # schema only; see get_queryset

    def get_queryset(self):
        return ranking_queryset(self.request.user)


class UserProfileView(APIView):
    """GET /users/<username>/ — ``UserPublic`` (never email or other private fields)."""

    permission_classes = [AllowAny]

    @extend_schema(responses={200: UserPublicSerializer, 404: _NOT_FOUND})
    def get(self, request, username: str):
        user = get_active_user_or_404(username, public_profile_queryset(request.user))
        return Response(UserPublicSerializer(user).data)


class FollowView(APIView):
    """POST / DELETE /users/<username>/follow/ — idempotent follow toggle."""

    permission_classes = [IsAuthenticated]

    @staticmethod
    def _state(target: User, *, following: bool) -> Response:
        return Response({"following": following, "followers_count": followers_count(target)})

    @extend_schema(
        request=None,
        responses={
            200: FollowStateSerializer,
            400: OpenApiResponse(description="cannot_follow_self"),
            404: _NOT_FOUND,
        },
    )
    def post(self, request, username: str):
        target = get_active_user_or_404(username)
        follow_user(request.user, target)
        return self._state(target, following=True)

    @extend_schema(
        request=None,
        responses={
            200: FollowStateSerializer,
            400: OpenApiResponse(description="cannot_follow_self"),
            404: _NOT_FOUND,
        },
    )
    def delete(self, request, username: str):
        target = get_active_user_or_404(username)
        unfollow_user(request.user, target)
        return self._state(target, following=False)


class _FollowListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = FollowUserSerializer
    queryset = User.objects.none()  # schema only; see get_queryset

    def build_queryset(self, target: User):
        raise NotImplementedError

    def get_queryset(self):
        target = get_active_user_or_404(self.kwargs["username"])
        return self.build_queryset(target)


class FollowersView(_FollowListView):
    """GET /users/<username>/followers/ — newest follower first."""

    def build_queryset(self, target: User):
        return followers_queryset(target, self.request.user)


class FollowingsView(_FollowListView):
    """GET /users/<username>/followings/ — most recently followed first."""

    def build_queryset(self, target: User):
        return followings_queryset(target, self.request.user)


class UserStatsView(APIView):
    """GET /users/<username>/stats/?year=YYYY — reading/activity statistics."""

    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                "year",
                OpenApiTypes.INT,
                description="조회할 연도 (기본: 올해, KST). 1900 ~ 올해",
            )
        ],
        responses={
            200: UserStatsSerializer,
            400: OpenApiResponse(description="validation_error (year)"),
            404: _NOT_FOUND,
        },
    )
    def get(self, request, username: str):
        user = get_active_user_or_404(username)
        query = StatsQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        return Response(UserStatsSerializer(user_stats(user, query.get_year())).data)
