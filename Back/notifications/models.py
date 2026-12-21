from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        FOLLOW = "FOLLOW", "팔로우"
        THREAD_LIKE = "THREAD_LIKE", "스레드 좋아요"
        THREAD_COMMENT = "THREAD_COMMENT", "스레드 댓글"
        LEVEL_UP = "LEVEL_UP", "등급 상승"
        BADGE_ACQUIRED = "BADGE_ACQUIRED", "배지 획득"
        CONTENT_HIDDEN = "CONTENT_HIDDEN", "게시물 숨김"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications_sent",
    )
    type = models.CharField("종류", max_length=20, choices=Type.choices)
    thread = models.ForeignKey(
        "threads.Thread",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    comment = models.ForeignKey(
        "threads.Comment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
    )
    payload = models.JSONField("데이터", default=dict, blank=True)
    is_read = models.BooleanField("읽음", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "알림"
        verbose_name_plural = "알림"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["recipient", "is_read", "-created_at"], name="notif_recipient_read_idx"
            ),
        ]

    def __str__(self):
        return f"[{self.type}] to user {self.recipient_id}"
