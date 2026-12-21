"""Request/response shapes for the recommendation API (spec §4.1 ``RecItem``, §4.8)."""

import re

from rest_framework import serializers

from books.models import Category
from books.serializers import BookListSerializer, CategoryOutSerializer
from core.utils import collapse_whitespace

from . import conf
from .datatypes import RecommendParams
from .models import RecommendationFeedback, RecommendationLog

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class OptionOutSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()


class RecommendationOptionsSerializer(serializers.Serializer):
    categories = CategoryOutSerializer(many=True)
    moods = OptionOutSerializer(many=True)
    difficulties = OptionOutSerializer(many=True)


class RecommendRequestSerializer(serializers.Serializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        required=False,
        allow_null=True,
        error_messages={
            "does_not_exist": "존재하지 않는 카테고리입니다.",
            "incorrect_type": "카테고리는 id(숫자)로 보내 주세요.",
        },
        help_text="카테고리 id. 생략하거나 null이면 전체 분야",
    )
    mood = serializers.ChoiceField(
        choices=[(option.value, option.label) for option in conf.MOODS],
        error_messages={"invalid_choice": "지원하지 않는 분위기입니다."},
    )
    difficulty = serializers.ChoiceField(
        choices=[(option.value, option.label) for option in conf.DIFFICULTIES],
        error_messages={"invalid_choice": "지원하지 않는 난이도입니다."},
    )
    extra_request = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=conf.EXTRA_REQUEST_MAX_LENGTH,
        default="",
        error_messages={
            "max_length": f"추가 요청은 {conf.EXTRA_REQUEST_MAX_LENGTH}자 이하로 입력해 주세요."
        },
    )

    def validate_extra_request(self, value: str) -> str:
        return collapse_whitespace(_CONTROL_CHARS_RE.sub(" ", value or ""))

    def to_params(self) -> RecommendParams:
        data = self.validated_data
        category = data.get("category")
        return RecommendParams(
            category_id=category.pk if category else None,
            category_name=category.name if category else None,
            mood=data["mood"],
            difficulty=data["difficulty"],
            extra_request=data.get("extra_request", ""),
        )


class RecItemSerializer(serializers.Serializer):
    """``RecItem {book: BookList, reason}``"""

    book = BookListSerializer(read_only=True)
    reason = serializers.CharField(read_only=True)


class RecommendationOutSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    source = serializers.ChoiceField(choices=RecommendationLog.Source.choices, read_only=True)
    items = RecItemSerializer(many=True, read_only=True)


class HistoryItemSerializer(RecItemSerializer):
    feedback = serializers.IntegerField(
        read_only=True, allow_null=True, help_text="내 피드백 1 | -1 | null"
    )


class RecommendationHistorySerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    params = serializers.DictField(
        read_only=True,
        help_text="{category, category_name, mood, difficulty, extra_request}",
    )
    source = serializers.CharField(read_only=True)
    items = HistoryItemSerializer(many=True, read_only=True)
    created_at = serializers.DateTimeField(read_only=True)


class FeedbackRequestSerializer(serializers.Serializer):
    book_id = serializers.IntegerField(min_value=1)
    value = serializers.ChoiceField(
        choices=RecommendationFeedback.Value.choices,
        error_messages={"invalid_choice": "value는 1 또는 -1이어야 합니다."},
    )


class RecommendationHealthSerializer(serializers.Serializer):
    vector_count = serializers.IntegerField()
    book_count = serializers.IntegerField()
    embedding_model = serializers.CharField(allow_null=True, help_text="컬렉션에 기록된 모델")
    api_configured = serializers.BooleanField()
    collection = serializers.CharField()
    configured_embedding_model = serializers.CharField()
    chat_model = serializers.CharField()
    model_mismatch = serializers.BooleanField()
