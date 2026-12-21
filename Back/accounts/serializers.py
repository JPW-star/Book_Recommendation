"""Account serializers (spec §4.1 shapes: UserMini, UserPublic, Me)."""

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import RegexValidator
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from books.models import Category
from books.serializers import CategoryOutSerializer, CategoryRefSerializer
from core.fields import IdRelatedField
from gamification.serializers import BadgeOutSerializer

from .models import User
from .selectors import STATS_MIN_YEAR, badge_board
from .services import USERNAME_RE, email_taken, register_user, username_taken

DELETE_CONFIRM_PHRASE = "탈퇴"


# ---------------------------------------------------------------------------
# output shapes
# ---------------------------------------------------------------------------
class UserMiniSerializer(serializers.ModelSerializer):
    """``UserMini {id, username, rank}``"""

    class Meta:
        model = User
        fields = ["id", "username", "rank"]
        read_only_fields = fields


class FollowUserSerializer(UserMiniSerializer):
    """``UserMini + is_following`` (followers/followings lists). ``is_following`` is relative
    to the viewer; use ``accounts.selectors.followers_queryset`` / ``followings_queryset``."""

    is_following = serializers.BooleanField(read_only=True)

    class Meta(UserMiniSerializer.Meta):
        fields = [*UserMiniSerializer.Meta.fields, "is_following"]
        read_only_fields = fields


class RankingUserSerializer(UserMiniSerializer):
    """``UserMini + reputation + is_following`` (``accounts.selectors.ranking_queryset``)."""

    is_following = serializers.BooleanField(read_only=True)

    class Meta(UserMiniSerializer.Meta):
        fields = [*UserMiniSerializer.Meta.fields, "reputation", "is_following"]
        read_only_fields = fields


class FollowStateSerializer(serializers.Serializer):
    """Response of POST/DELETE /users/<username>/follow/."""

    following = serializers.BooleanField()
    followers_count = serializers.IntegerField()


class UserGenreCountSerializer(serializers.Serializer):
    category = CategoryRefSerializer()
    count = serializers.IntegerField()


class UserShelfCountsSerializer(serializers.Serializer):
    WISH = serializers.IntegerField()
    READING = serializers.IntegerField()
    READ = serializers.IntegerField()


class UserStatsSerializer(serializers.Serializer):
    """Shape of ``accounts.selectors.user_stats`` (GET /users/<username>/stats/)."""

    year = serializers.IntegerField()
    activity = serializers.DictField(
        child=serializers.IntegerField(),
        help_text='{"YYYY-MM-DD": n} — 그 해 KST 날짜별 스레드+댓글 수 (활동이 있는 날만)',
    )
    read_by_month = serializers.DictField(
        child=serializers.IntegerField(),
        help_text='{"1".."12": n} — 그 해 finished_at 기준 다 읽은 책 수 (12개월 모두 포함)',
    )
    genre_distribution = UserGenreCountSerializer(
        many=True, help_text="전체 기간 다 읽은 책의 카테고리 분포 (많은 순)"
    )
    shelf_counts = UserShelfCountsSerializer(help_text="전체 기간 서재 상태별 권수")


class StatsQuerySerializer(serializers.Serializer):
    """``?year=YYYY`` (default: the current Asia/Seoul year)."""

    year = serializers.IntegerField(
        required=False,
        min_value=STATS_MIN_YEAR,
        error_messages={
            "invalid": "연도는 숫자로 입력해 주세요.",
            "min_value": f"연도는 {STATS_MIN_YEAR}년 이후로 입력해 주세요.",
        },
    )

    def validate_year(self, value: int) -> int:
        if value > timezone.localdate().year:
            raise serializers.ValidationError("미래 연도의 통계는 볼 수 없습니다.")
        return value

    def get_year(self) -> int:
        return self.validated_data.get("year") or timezone.localdate().year


class UserPublicSerializer(serializers.ModelSerializer):
    """``UserPublic``. Use ``accounts.selectors.public_profile_queryset(viewer)``.

    Never exposes email, notifications or other private fields. ``badges`` lists every
    badge (``accounts.selectors.badge_board``) with ``acquired_at`` null when not earned.
    """

    followers_count = serializers.IntegerField(read_only=True)
    followings_count = serializers.IntegerField(read_only=True)
    threads_count = serializers.IntegerField(read_only=True)
    read_count = serializers.IntegerField(read_only=True)
    is_following = serializers.BooleanField(read_only=True)
    badges = serializers.SerializerMethodField(
        help_text="모든 배지. 아직 얻지 못한 배지는 acquired_at이 null"
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "bio",
            "rank",
            "reputation",
            "date_joined",
            "followers_count",
            "followings_count",
            "threads_count",
            "read_count",
            "is_following",
            "badges",
        ]
        read_only_fields = fields

    @extend_schema_field(BadgeOutSerializer(many=True))
    def get_badges(self, obj):
        return BadgeOutSerializer(badge_board(obj), many=True).data


class MeSerializer(serializers.ModelSerializer):
    """``Me``. Use ``accounts.selectors.get_me(user)`` for the annotated instance."""

    followers_count = serializers.IntegerField(read_only=True)
    followings_count = serializers.IntegerField(read_only=True)
    unread_notifications = serializers.IntegerField(read_only=True)
    favorite_categories = CategoryOutSerializer(many=True, read_only=True)
    has_google = serializers.SerializerMethodField()
    has_password = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "bio",
            "rank",
            "reputation",
            "attendance_count",
            "date_joined",
            "is_staff",
            "followers_count",
            "followings_count",
            "favorite_categories",
            "unread_notifications",
            "has_google",
            "has_password",
        ]
        read_only_fields = fields

    def get_has_google(self, obj) -> bool:
        return bool(obj.google_sub)

    def get_has_password(self, obj) -> bool:
        return obj.has_usable_password()


# ---------------------------------------------------------------------------
# input
# ---------------------------------------------------------------------------
def _run_password_validators(password: str, user: User, field: str) -> None:
    try:
        password_validation.validate_password(password, user=user)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({field: list(exc.messages)}) from exc


class MeUpdateSerializer(serializers.ModelSerializer):
    """PATCH /users/me/ — ``{email?, bio?, favorite_category_ids?}``. Username is immutable."""

    favorite_category_ids = IdRelatedField(
        source="favorite_categories",
        queryset=Category.objects.all(),
        many=True,
        required=False,
    )

    class Meta:
        model = User
        fields = ["email", "bio", "favorite_category_ids"]
        extra_kwargs = {
            "email": {"required": False, "allow_blank": False},
            "bio": {"required": False},
        }

    def validate_email(self, value: str) -> str:
        value = value.strip()
        if email_taken(value, exclude_pk=self.instance.pk):
            raise serializers.ValidationError("이미 사용 중인 이메일입니다.")
        return value


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(
        min_length=3,
        max_length=20,
        validators=[
            RegexValidator(
                USERNAME_RE, "아이디는 3~20자의 영문, 숫자, 밑줄(_)만 사용할 수 있습니다."
            )
        ],
    )
    email = serializers.EmailField(max_length=254)
    password1 = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
    password2 = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)

    def validate_username(self, value: str) -> str:
        if username_taken(value):
            raise serializers.ValidationError("이미 사용 중인 아이디입니다.")
        return value

    def validate_email(self, value: str) -> str:
        value = value.strip()
        if email_taken(value):
            raise serializers.ValidationError("이미 사용 중인 이메일입니다.")
        return value

    def validate(self, attrs):
        if attrs["password1"] != attrs["password2"]:
            raise serializers.ValidationError({"password2": ["비밀번호가 일치하지 않습니다."]})
        probe = User(username=attrs["username"], email=attrs["email"])
        _run_password_validators(attrs["password1"], probe, "password1")
        return attrs

    def create(self, validated_data):
        return register_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password1"],
        )


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(trim_whitespace=False, max_length=128)


class GoogleLoginSerializer(serializers.Serializer):
    credential = serializers.CharField(max_length=4096)


class PasswordChangeSerializer(serializers.Serializer):
    """``old_password`` is required unless the account has no usable password (Google-only)."""

    old_password = serializers.CharField(
        trim_whitespace=False, required=False, allow_blank=True, max_length=128
    )
    new_password1 = serializers.CharField(trim_whitespace=False, max_length=128)
    new_password2 = serializers.CharField(trim_whitespace=False, max_length=128)

    def validate(self, attrs):
        user: User = self.context["request"].user
        if user.has_usable_password() and not user.check_password(attrs.get("old_password", "")):
            raise serializers.ValidationError(
                {"old_password": ["현재 비밀번호가 올바르지 않습니다."]}
            )
        if attrs["new_password1"] != attrs["new_password2"]:
            raise serializers.ValidationError({"new_password2": ["비밀번호가 일치하지 않습니다."]})
        _run_password_validators(attrs["new_password1"], user, "new_password1")
        return attrs


class AccountDeleteSerializer(serializers.Serializer):
    """``{password}``, or ``{confirm: "탈퇴"}`` for Google-only accounts."""

    password = serializers.CharField(
        trim_whitespace=False, required=False, allow_blank=True, max_length=128
    )
    confirm = serializers.CharField(required=False, allow_blank=True, max_length=20)

    def validate(self, attrs):
        user: User = self.context["request"].user
        if user.has_usable_password():
            if not user.check_password(attrs.get("password", "")):
                raise serializers.ValidationError({"password": ["비밀번호가 올바르지 않습니다."]})
        elif attrs.get("confirm") != DELETE_CONFIRM_PHRASE:
            raise serializers.ValidationError(
                {"confirm": [f"탈퇴하려면 '{DELETE_CONFIRM_PHRASE}'를 입력해 주세요."]}
            )
        return attrs
