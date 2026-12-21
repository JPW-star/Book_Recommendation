"""Notification output shape (spec §4.1 ``Notification``)."""

from rest_framework import serializers

from accounts.serializers import UserMiniSerializer
from threads.models import Thread

from .messages import render_message
from .models import Notification


class NotificationThreadSerializer(serializers.ModelSerializer):
    """``{id, title}`` of the related thread (``null`` once the thread is deleted)."""

    class Meta:
        model = Thread
        fields = ["id", "title"]
        read_only_fields = fields


class NotificationSerializer(serializers.ModelSerializer):
    """``{id, type, actor, thread, comment_id, payload, message, is_read, created_at}``.

    Use ``notifications.selectors.notifications_for`` (actor/thread joined) so ``message``
    and the nested objects never trigger per-row queries.
    """

    actor = UserMiniSerializer(read_only=True, allow_null=True)
    thread = NotificationThreadSerializer(read_only=True, allow_null=True)
    comment_id = serializers.IntegerField(read_only=True, allow_null=True)
    message = serializers.SerializerMethodField(help_text="서버가 만든 한국어 알림 문장")

    class Meta:
        model = Notification
        fields = [
            "id",
            "type",
            "actor",
            "thread",
            "comment_id",
            "payload",
            "message",
            "is_read",
            "created_at",
        ]
        read_only_fields = fields

    def get_message(self, obj: Notification) -> str:
        return render_message(obj)


class UnreadCountSerializer(serializers.Serializer):
    count = serializers.IntegerField()
