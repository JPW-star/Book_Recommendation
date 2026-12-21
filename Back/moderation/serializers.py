"""Report shapes (spec §4.7)."""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from accounts.serializers import UserMiniSerializer
from core.fields import IdField
from core.utils import collapse_whitespace, truncate

from .models import Report
from .services import ACTIONS, TARGET_THREAD, TARGET_TYPES

TARGET_EXCERPT_LENGTH = 100


# ---------------------------------------------------------------------------
# input
# ---------------------------------------------------------------------------
class ReportCreateSerializer(serializers.Serializer):
    """POST /reports/ ``{target_type, target_id, reason, detail?}``."""

    target_type = serializers.ChoiceField(
        choices=TARGET_TYPES,
        error_messages={"invalid_choice": "신고 대상은 thread 또는 comment만 가능합니다."},
    )
    target_id = IdField()
    reason = serializers.ChoiceField(
        choices=Report.Reason.choices,
        error_messages={"invalid_choice": "신고 사유를 선택해 주세요."},
    )
    detail = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=Report._meta.get_field("detail").max_length,
        default="",
        error_messages={"max_length": "자세한 내용은 500자 이내로 입력해 주세요."},
    )


class ReportResolveSerializer(serializers.Serializer):
    """POST /moderation/reports/{id}/resolve/ ``{action: hide|dismiss}``."""

    action = serializers.ChoiceField(
        choices=ACTIONS,
        error_messages={"invalid_choice": "action은 hide 또는 dismiss만 가능합니다."},
    )


class ReportQuerySerializer(serializers.Serializer):
    """Query parameters of GET /moderation/reports/."""

    status = serializers.ChoiceField(
        choices=Report.Status.values,
        required=False,
        default=Report.Status.PENDING,
        help_text="기본 PENDING",
        error_messages={"invalid_choice": "status는 PENDING, RESOLVED, DISMISSED 중 하나입니다."},
    )


# ---------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------
class ReportCreatedSerializer(serializers.ModelSerializer):
    """201 body of POST /reports/."""

    target_type = serializers.ChoiceField(choices=TARGET_TYPES, read_only=True)
    target_id = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = ["id", "target_type", "target_id", "reason", "detail", "created_at"]
        read_only_fields = fields

    def get_target_id(self, obj) -> int:
        return obj.thread_id or obj.comment_id


class ReportTargetSerializer(serializers.Serializer):
    """Summary of the reported thread/comment.

    * ``excerpt``: thread title, or the first 100 characters of the comment
    * ``title``: thread title (null for comments)
    * ``content``: first 100 characters of the body (whitespace collapsed)
    * ``thread_id``: the thread itself, or the comment's parent thread (for admin links)
    """

    id = serializers.IntegerField()
    excerpt = serializers.CharField()
    title = serializers.CharField(allow_null=True)
    content = serializers.CharField()
    user = UserMiniSerializer()
    is_hidden = serializers.BooleanField()
    thread_id = serializers.IntegerField()


class ReportOutSerializer(serializers.ModelSerializer):
    """Staff report queue row. Use with ``selectors.report_queue``."""

    target_type = serializers.ChoiceField(choices=TARGET_TYPES, read_only=True)
    target = serializers.SerializerMethodField()
    reporter = UserMiniSerializer(read_only=True)
    resolved_by = UserMiniSerializer(read_only=True, allow_null=True)
    # plain string on purpose: a second "status" enum (books' shelf status) would make
    # drf-spectacular warn about an enum name collision
    status = serializers.CharField(read_only=True, help_text="PENDING | RESOLVED | DISMISSED")
    report_count = serializers.IntegerField(
        read_only=True, default=0, help_text="같은 대상에 대한 PENDING 신고 수"
    )

    class Meta:
        model = Report
        fields = [
            "id",
            "target_type",
            "target",
            "reason",
            "detail",
            "reporter",
            "status",
            "created_at",
            "resolved_by",
            "resolved_at",
            "report_count",
        ]
        read_only_fields = fields

    @extend_schema_field(ReportTargetSerializer)
    def get_target(self, obj) -> dict:
        is_thread = obj.target_type == TARGET_THREAD
        target = obj.thread if is_thread else obj.comment
        content = truncate(collapse_whitespace(target.content), TARGET_EXCERPT_LENGTH)
        return {
            "id": target.pk,
            "excerpt": target.title if is_thread else content,
            "title": target.title if is_thread else None,
            "content": content,
            "user": UserMiniSerializer(target.user).data,
            "is_hidden": target.is_hidden,
            "thread_id": target.pk if is_thread else target.thread_id,
        }


class UnhideOutSerializer(serializers.Serializer):
    target_type = serializers.ChoiceField(choices=TARGET_TYPES)
    id = serializers.IntegerField()
    is_hidden = serializers.BooleanField()
