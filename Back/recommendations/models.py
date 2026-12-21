from django.conf import settings
from django.db import models
from django.db.models import Q


class RecommendationLog(models.Model):
    class Source(models.TextChoices):
        AI = "AI", "AI"
        FALLBACK = "FALLBACK", "폴백"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recommendation_logs"
    )
    params = models.JSONField("요청 파라미터", default=dict)
    expanded_query = models.TextField("확장 질의", blank=True)
    source = models.CharField("출처", max_length=10, choices=Source.choices)
    book_ids = models.JSONField("추천 도서 ID", default=list)
    reasons = models.JSONField("추천 사유", default=dict, help_text='{"<book_id>": "사유"}')
    latency_ms = models.PositiveIntegerField("소요 시간(ms)", default=0)
    prompt_version = models.CharField("프롬프트 버전", max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "추천 기록"
        verbose_name_plural = "추천 기록"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="rec_log_user_created_idx"),
        ]

    def __str__(self):
        return f"#{self.pk} user {self.user_id} {self.source}"


class RecommendationFeedback(models.Model):
    class Value(models.IntegerChoices):
        UP = 1, "좋아요"
        DOWN = -1, "별로예요"

    log = models.ForeignKey(RecommendationLog, on_delete=models.CASCADE, related_name="feedback")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recommendation_feedback"
    )
    book = models.ForeignKey(
        "books.Book", on_delete=models.CASCADE, related_name="recommendation_feedback"
    )
    value = models.SmallIntegerField("평가", choices=Value.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "추천 피드백"
        verbose_name_plural = "추천 피드백"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["log", "book", "user"], name="unique_rec_feedback"),
            models.CheckConstraint(condition=Q(value__in=[1, -1]), name="rec_feedback_value_pm1"),
        ]

    def __str__(self):
        return f"log {self.log_id} book {self.book_id} {self.value:+d}"
