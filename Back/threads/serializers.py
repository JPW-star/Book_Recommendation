"""Thread/comment shapes (spec §4.1) and inputs (spec §4.5).

Output serializers read the annotations added by ``threads.selectors`` and need
``context={"request": request}`` (viewer-dependent fields: ``is_owner``, staff-only
``is_hidden``). Without a request they treat the viewer as anonymous instead of crashing.
"""

from django.utils import timezone
from rest_framework import serializers

from accounts.serializers import UserMiniSerializer
from books.models import Book
from books.serializers import BookMiniSerializer
from core.fields import IdRelatedField
from core.utils import collapse_whitespace, truncate

from .models import COMMENT_MAX_LENGTH, Comment, Thread
from .selectors import EXCERPT_LENGTH, is_staff

THREAD_TITLE_MAX_LENGTH = Thread._meta.get_field("title").max_length


def _viewer(serializer):
    request = serializer.context.get("request")
    return getattr(request, "user", None)


def _staff_only_hidden_field():
    # not read_only on purpose: drf-spectacular marks every read-only field as required, but
    # this key is absent for non-staff viewers. These serializers are output-only.
    return serializers.BooleanField(
        required=False, help_text="staff 전용 (일반 사용자 응답에는 없음)"
    )


class _StaffOnlyHiddenFlagMixin:
    """Drop ``is_hidden`` from the output unless the viewer is staff."""

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not is_staff(_viewer(self)):
            data.pop("is_hidden", None)
        return data


# ---------------------------------------------------------------------------
# threads (output)
# ---------------------------------------------------------------------------
class ThreadListSerializer(_StaffOnlyHiddenFlagMixin, serializers.ModelSerializer):
    """``ThreadList``. Use with ``selectors.thread_list_queryset``.

    ``is_hidden`` is only present for staff viewers.
    """

    excerpt = serializers.SerializerMethodField()
    book = BookMiniSerializer(read_only=True)
    user = UserMiniSerializer(read_only=True)
    like_count = serializers.IntegerField(read_only=True, default=0)
    comment_count = serializers.IntegerField(read_only=True, default=0)
    is_liked = serializers.BooleanField(read_only=True, default=False)
    is_hidden = _staff_only_hidden_field()

    class Meta:
        model = Thread
        fields = [
            "id",
            "title",
            "excerpt",
            "book",
            "user",
            "read_date",
            "like_count",
            "comment_count",
            "is_liked",
            "is_hidden",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_excerpt(self, obj) -> str:
        source = getattr(obj, "content_head", None)
        if source is None:
            source = obj.content
        return truncate(collapse_whitespace(source), EXCERPT_LENGTH)


class ThreadDetailSerializer(_StaffOnlyHiddenFlagMixin, serializers.ModelSerializer):
    """``ThreadDetail``. Use with ``selectors.thread_detail_queryset``.

    ``my_rating`` is the thread AUTHOR's shelf rating for the book (or null).
    """

    book = BookMiniSerializer(read_only=True)
    user = UserMiniSerializer(read_only=True)
    like_count = serializers.IntegerField(read_only=True, default=0)
    comment_count = serializers.IntegerField(read_only=True, default=0)
    is_liked = serializers.BooleanField(read_only=True, default=False)
    is_owner = serializers.SerializerMethodField()
    my_rating = serializers.IntegerField(read_only=True, allow_null=True, default=None)
    is_hidden = _staff_only_hidden_field()

    class Meta:
        model = Thread
        fields = [
            "id",
            "title",
            "content",
            "book",
            "user",
            "read_date",
            "like_count",
            "comment_count",
            "is_liked",
            "is_owner",
            "my_rating",
            "is_hidden",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_is_owner(self, obj) -> bool:
        viewer = _viewer(self)
        return bool(viewer is not None and viewer.is_authenticated and obj.user_id == viewer.pk)


class ThreadLikeOutSerializer(serializers.Serializer):
    liked = serializers.BooleanField()
    like_count = serializers.IntegerField()


# ---------------------------------------------------------------------------
# threads (input)
# ---------------------------------------------------------------------------
def _validate_read_date(value):
    if value is not None and value > timezone.localdate():
        raise serializers.ValidationError("읽은 날은 오늘 이후로 정할 수 없습니다.")
    return value


class _ThreadFieldsSerializer(serializers.Serializer):
    title = serializers.CharField(
        max_length=THREAD_TITLE_MAX_LENGTH,
        error_messages={
            "blank": "제목을 입력해 주세요.",
            "max_length": f"제목은 {THREAD_TITLE_MAX_LENGTH}자 이내로 입력해 주세요.",
        },
    )
    content = serializers.CharField(error_messages={"blank": "내용을 입력해 주세요."})
    read_date = serializers.DateField(required=False, allow_null=True)

    def validate_read_date(self, value):
        return _validate_read_date(value)


class ThreadCreateSerializer(_ThreadFieldsSerializer):
    """POST /threads/ ``{book, title, content, read_date?}``."""

    book = IdRelatedField(
        queryset=Book.objects.all(),
        error_messages={
            "does_not_exist": "존재하지 않는 도서입니다.",
            "incorrect_type": "도서 id가 올바르지 않습니다.",
        },
    )


class ThreadUpdateSerializer(_ThreadFieldsSerializer):
    """PATCH /threads/{id}/ ``{title?, content?, read_date?}``. The book is immutable."""

    def validate(self, attrs):
        if "book" in self.initial_data:
            raise serializers.ValidationError({"book": ["도서는 변경할 수 없습니다."]})
        return attrs


# ---------------------------------------------------------------------------
# comments
# ---------------------------------------------------------------------------
class CommentOutSerializer(_StaffOnlyHiddenFlagMixin, serializers.ModelSerializer):
    """``CommentOut {id, thread, user, content, is_owner, created_at, updated_at}``.

    ``is_hidden`` is only present for staff viewers.
    """

    user = UserMiniSerializer(read_only=True)
    is_owner = serializers.SerializerMethodField()
    is_hidden = _staff_only_hidden_field()

    class Meta:
        model = Comment
        fields = [
            "id",
            "thread",
            "user",
            "content",
            "is_owner",
            "is_hidden",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_is_owner(self, obj) -> bool:
        viewer = _viewer(self)
        return bool(viewer is not None and viewer.is_authenticated and obj.user_id == viewer.pk)


class CommentWriteSerializer(serializers.Serializer):
    """POST /threads/{id}/comments/ and PATCH /comments/{id}/ ``{content}``."""

    content = serializers.CharField(
        max_length=COMMENT_MAX_LENGTH,
        error_messages={
            "blank": "댓글 내용을 입력해 주세요.",
            "max_length": f"댓글은 {COMMENT_MAX_LENGTH}자 이내로 입력해 주세요.",
        },
    )
