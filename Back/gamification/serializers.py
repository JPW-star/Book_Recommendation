"""Badge output shapes (spec §4.1 ``BadgeOut``)."""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import Badge, UserBadge


class BadgeOutSerializer(serializers.ModelSerializer):
    """``BadgeOut`` from a Badge. ``acquired_at`` is read from an attribute/annotation if set."""

    acquired_at = serializers.SerializerMethodField()

    class Meta:
        model = Badge
        fields = ["code", "name", "description", "icon", "acquired_at"]
        read_only_fields = fields

    @extend_schema_field(serializers.DateTimeField(allow_null=True))
    def get_acquired_at(self, obj):
        value = getattr(obj, "acquired_at", None)
        return serializers.DateTimeField().to_representation(value) if value else None


class UserBadgeOutSerializer(serializers.ModelSerializer):
    """``BadgeOut`` from a UserBadge (select_related("badge"))."""

    code = serializers.CharField(source="badge.code", read_only=True)
    name = serializers.CharField(source="badge.name", read_only=True)
    description = serializers.CharField(source="badge.description", read_only=True)
    icon = serializers.CharField(source="badge.icon", read_only=True)

    class Meta:
        model = UserBadge
        fields = ["code", "name", "description", "icon", "acquired_at"]
        read_only_fields = fields
