"""Account serializers (spec §4.1 shapes: UserMini, UserPublic, Me)."""

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import RegexValidator
from rest_framework import serializers

from books.models import Category
from books.serializers import CategoryOutSerializer
from gamification.serializers import UserBadgeOutSerializer

from .models import User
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


class UserPublicSerializer(serializers.ModelSerializer):
    """``UserPublic``. Use ``accounts.selectors.public_profile_queryset(viewer)``.

    Never exposes email, notifications or other private fields.
    """

    followers_count = serializers.IntegerField(read_only=True)
    followings_count = serializers.IntegerField(read_only=True)
    threads_count = serializers.IntegerField(read_only=True)
    read_count = serializers.IntegerField(read_only=True)
    is_following = serializers.BooleanField(read_only=True)
    badges = UserBadgeOutSerializer(source="user_badges", many=True, read_only=True)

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

    favorite_category_ids = serializers.PrimaryKeyRelatedField(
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
