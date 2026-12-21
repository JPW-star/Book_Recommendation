"""Thread, like and comment endpoints (spec §4.5).

Reads go through ``threads.selectors`` (fixed query counts, hidden content filtered for
non-staff); writes go through ``threads.services`` (atomic + gamification + notifications).
"""

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, serializers, status
from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.selectors import get_active_user_or_404
from core.fields import IdField

from . import services
from .models import Comment, Thread
from .permissions import CommentObjectPermission, ThreadObjectPermission
from .selectors import (
    ORDERING_NEWEST,
    ORDERINGS,
    comment_list_queryset,
    filter_threads,
    order_threads,
    thread_detail_queryset,
    thread_list_queryset,
    top_threads,
    visible_comments,
    visible_threads,
)
from .serializers import (
    CommentOutSerializer,
    CommentWriteSerializer,
    ThreadCreateSerializer,
    ThreadDetailSerializer,
    ThreadLikeOutSerializer,
    ThreadListSerializer,
    ThreadUpdateSerializer,
)

FEED_FOLLOWING = "following"

_THREAD_ID = OpenApiParameter("id", int, OpenApiParameter.PATH, description="스레드 id")
_COMMENT_ID = OpenApiParameter("id", int, OpenApiParameter.PATH, description="댓글 id")
_USERNAME = OpenApiParameter("username", str, OpenApiParameter.PATH, description="사용자 아이디")


class ThreadListQuerySerializer(serializers.Serializer):
    """Query parameters of ``GET /threads/`` (empty values are ignored)."""

    book = IdField(required=False, help_text="도서 id")
    user = serializers.CharField(required=False, max_length=150, help_text="작성자 username")
    feed = serializers.ChoiceField(
        choices=[FEED_FOLLOWING],
        required=False,
        help_text="following: 내가 팔로우한 사용자의 글 (로그인 필요)",
        error_messages={"invalid_choice": "feed는 following만 사용할 수 있습니다."},
    )
    search = serializers.CharField(required=False, max_length=100, help_text="제목·내용 검색")
    ordering = serializers.ChoiceField(
        choices=list(ORDERINGS),
        required=False,
        default=ORDERING_NEWEST,
        error_messages={"invalid_choice": "지원하지 않는 정렬 기준입니다."},
    )


def _query_params(serializer_class, request) -> dict:
    data = {key: value for key, value in request.query_params.items() if value.strip() != ""}
    serializer = serializer_class(data=data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def _thread_detail_data(request, thread_id: int) -> dict:
    thread = thread_detail_queryset(request.user).get(pk=thread_id)
    return ThreadDetailSerializer(thread, context={"request": request}).data


# ---------------------------------------------------------------------------
# threads
# ---------------------------------------------------------------------------
class ThreadListCreateView(generics.ListCreateAPIView):
    queryset = Thread.objects.none()  # schema introspection only; see get_queryset
    serializer_class = ThreadListSerializer

    def get_queryset(self):
        params = _query_params(ThreadListQuerySerializer, self.request)
        viewer = self.request.user
        following = params.get("feed") == FEED_FOLLOWING
        if following and not viewer.is_authenticated:
            raise NotAuthenticated("팔로잉 피드는 로그인 후 볼 수 있습니다.")
        qs = filter_threads(
            thread_list_queryset(viewer),
            viewer=viewer,
            book=params.get("book"),
            username=params.get("user"),
            following=following,
            search=params.get("search"),
        )
        return order_threads(qs, params["ordering"])

    @extend_schema(
        summary="스레드 목록",
        parameters=[ThreadListQuerySerializer],
        responses={200: ThreadListSerializer(many=True), 401: OpenApiResponse()},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="스레드 작성",
        request=ThreadCreateSerializer,
        responses={201: ThreadDetailSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = ThreadCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        thread = services.create_thread(request.user, **serializer.validated_data)
        return Response(_thread_detail_data(request, thread.pk), status=status.HTTP_201_CREATED)


class ThreadTopView(APIView):
    @extend_schema(
        summary="인기 스레드",
        description="최근 30일 좋아요 상위 5개(부족하면 전체 기간에서 채움)",
        responses=ThreadListSerializer(many=True),
    )
    def get(self, request):
        threads = top_threads(request.user)
        return Response(ThreadListSerializer(threads, many=True, context={"request": request}).data)


class ThreadDetailView(generics.GenericAPIView):
    queryset = Thread.objects.none()  # schema introspection only; see get_queryset
    serializer_class = ThreadDetailSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, ThreadObjectPermission]

    def get_queryset(self):
        return thread_detail_queryset(self.request.user)

    @extend_schema(summary="스레드 상세", parameters=[_THREAD_ID])
    def get(self, request, pk):
        return Response(self.get_serializer(self.get_object()).data)

    @extend_schema(
        summary="스레드 수정 (작성자)",
        parameters=[_THREAD_ID],
        request=ThreadUpdateSerializer,
        responses=ThreadDetailSerializer,
    )
    def patch(self, request, pk):
        thread = self.get_object()
        serializer = ThreadUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        services.update_thread(thread, **serializer.validated_data)
        return Response(self.get_serializer(thread).data)

    @extend_schema(
        summary="스레드 삭제 (작성자·staff)", parameters=[_THREAD_ID], responses={204: None}
    )
    def delete(self, request, pk):
        services.delete_thread(self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)


class ThreadLikeView(APIView):
    permission_classes = [IsAuthenticated]

    def _thread(self, request, pk) -> Thread:
        return get_object_or_404(visible_threads(request.user).select_related("user"), pk=pk)

    def _respond(self, thread: Thread, liked: bool) -> Response:
        return Response({"liked": liked, "like_count": services.like_count(thread)})

    @extend_schema(
        summary="스레드 좋아요 (멱등)",
        parameters=[_THREAD_ID],
        request=None,
        responses=ThreadLikeOutSerializer,
    )
    def post(self, request, pk):
        thread = self._thread(request, pk)
        services.like_thread(thread, request.user)
        return self._respond(thread, liked=True)

    @extend_schema(
        summary="스레드 좋아요 취소 (멱등)",
        parameters=[_THREAD_ID],
        request=None,
        responses={200: ThreadLikeOutSerializer},
    )
    def delete(self, request, pk):
        thread = self._thread(request, pk)
        services.unlike_thread(thread, request.user)
        return self._respond(thread, liked=False)


class UserThreadListView(generics.ListAPIView):
    queryset = Thread.objects.none()  # schema introspection only; see get_queryset
    serializer_class = ThreadListSerializer

    def get_queryset(self):
        if not hasattr(self, "_author"):
            # same lookup as the profile: active users only, exact then case-insensitive match
            self._author = get_active_user_or_404(self.kwargs["username"])
        author = self._author
        return order_threads(thread_list_queryset(self.request.user).filter(user=author))

    @extend_schema(summary="사용자의 스레드 목록", parameters=[_USERNAME])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


# ---------------------------------------------------------------------------
# comments
# ---------------------------------------------------------------------------
class ThreadCommentListCreateView(generics.ListCreateAPIView):
    queryset = Comment.objects.none()  # schema introspection only; see get_queryset
    serializer_class = CommentOutSerializer

    def get_thread(self) -> Thread:
        if not hasattr(self, "_thread"):
            self._thread = get_object_or_404(
                visible_threads(self.request.user).select_related("user"), pk=self.kwargs["pk"]
            )
        return self._thread

    def get_queryset(self):
        return comment_list_queryset(self.request.user, self.get_thread())

    @extend_schema(summary="댓글 목록 (오래된 순)", parameters=[_THREAD_ID])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="댓글 작성",
        parameters=[_THREAD_ID],
        request=CommentWriteSerializer,
        responses={201: CommentOutSerializer},
    )
    def post(self, request, *args, **kwargs):
        thread = self.get_thread()
        serializer = CommentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = services.create_comment(
            thread, request.user, content=serializer.validated_data["content"]
        )
        return Response(self.get_serializer(comment).data, status=status.HTTP_201_CREATED)


class CommentDetailView(generics.GenericAPIView):
    queryset = Comment.objects.none()  # schema introspection only; see get_queryset
    serializer_class = CommentOutSerializer
    permission_classes = [IsAuthenticated, CommentObjectPermission]

    def get_queryset(self):
        return visible_comments(self.request.user).select_related("user", "thread")

    @extend_schema(
        summary="댓글 수정 (작성자)",
        parameters=[_COMMENT_ID],
        request=CommentWriteSerializer,
        responses=CommentOutSerializer,
    )
    def patch(self, request, pk):
        comment = self.get_object()
        serializer = CommentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.update_comment(comment, content=serializer.validated_data["content"])
        return Response(self.get_serializer(comment).data)

    @extend_schema(
        summary="댓글 삭제 (작성자·스레드 작성자·staff)",
        parameters=[_COMMENT_ID],
        responses={204: None},
    )
    def delete(self, request, pk):
        services.delete_comment(self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)
