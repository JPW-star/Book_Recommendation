from django.conf import settings
from django.db import models
from django.db.models import Q


class Report(models.Model):
    """A user report against exactly one thread or one comment."""

    class Reason(models.TextChoices):
        SPAM = "SPAM", "스팸/홍보"
        ABUSE = "ABUSE", "욕설/비방"
        SPOILER = "SPOILER", "스포일러"
        INAPPROPRIATE = "INAPPROPRIATE", "부적절한 내용"
        OTHER = "OTHER", "기타"

    class Status(models.TextChoices):
        PENDING = "PENDING", "대기"
        RESOLVED = "RESOLVED", "처리됨"
        DISMISSED = "DISMISSED", "기각"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports_made"
    )
    thread = models.ForeignKey(
        "threads.Thread", on_delete=models.CASCADE, null=True, blank=True, related_name="reports"
    )
    comment = models.ForeignKey(
        "threads.Comment", on_delete=models.CASCADE, null=True, blank=True, related_name="reports"
    )
    reason = models.CharField("사유", max_length=20, choices=Reason.choices)
    detail = models.CharField("상세", max_length=500, blank=True)
    status = models.CharField("상태", max_length=10, choices=Status.choices, default=Status.PENDING)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports_resolved",
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "신고"
        verbose_name_plural = "신고"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(thread__isnull=False, comment__isnull=True)
                    | Q(thread__isnull=True, comment__isnull=False)
                ),
                name="report_exactly_one_target",
            ),
            models.UniqueConstraint(
                fields=["reporter", "thread"],
                condition=Q(thread__isnull=False),
                name="unique_report_thread",
            ),
            models.UniqueConstraint(
                fields=["reporter", "comment"],
                condition=Q(comment__isnull=False),
                name="unique_report_comment",
            ),
        ]
        indexes = [
            models.Index(fields=["status", "-created_at"], name="moderation_report_status_idx"),
        ]

    def __str__(self):
        target = f"thread {self.thread_id}" if self.thread_id else f"comment {self.comment_id}"
        return f"[{self.status}] {self.reason} on {target}"

    @property
    def target_type(self) -> str:
        return "thread" if self.thread_id else "comment"
