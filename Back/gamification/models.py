from django.conf import settings
from django.db import models


class Badge(models.Model):
    class Rule(models.TextChoices):
        THREAD_COUNT = "THREAD_COUNT", "스레드 작성 수"
        COMMENT_COUNT = "COMMENT_COUNT", "댓글 작성 수"
        ATTENDANCE_COUNT = "ATTENDANCE_COUNT", "출석 수"
        READ_COUNT = "READ_COUNT", "다 읽은 책 수"
        RATING_COUNT = "RATING_COUNT", "별점 수"
        FOLLOWER_COUNT = "FOLLOWER_COUNT", "팔로워 수"

    code = models.CharField("코드", max_length=50, unique=True)
    name = models.CharField("이름", max_length=50)
    description = models.CharField("설명", max_length=200)
    icon = models.CharField("아이콘", max_length=20, help_text="이모지")
    rule = models.CharField("규칙", max_length=20, choices=Rule.choices)
    threshold = models.PositiveIntegerField("기준값")

    class Meta:
        verbose_name = "배지"
        verbose_name_plural = "배지"
        ordering = ["id"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class UserBadge(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_badges"
    )
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name="user_badges")
    acquired_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "획득 배지"
        verbose_name_plural = "획득 배지"
        ordering = ["acquired_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "badge"], name="unique_user_badge"),
        ]

    def __str__(self):
        return f"user {self.user_id} - badge {self.badge_id}"


class ReputationEvent(models.Model):
    """Reputation ledger. One row per (user, kind, object) so points can't be farmed or doubled.

    ``object_id`` meaning per kind:
      THREAD -> Thread.pk, COMMENT -> Comment.pk, ATTENDANCE -> Attendance.pk,
      LIKE_RECEIVED -> ``gamification.services.like_object_id(thread_id, liker_id)``
    """

    class Kind(models.TextChoices):
        THREAD = "THREAD", "스레드 작성"
        COMMENT = "COMMENT", "댓글 작성"
        ATTENDANCE = "ATTENDANCE", "출석"
        LIKE_RECEIVED = "LIKE_RECEIVED", "좋아요 받음"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reputation_events"
    )
    kind = models.CharField("종류", max_length=20, choices=Kind.choices)
    object_id = models.PositiveBigIntegerField("대상 ID", null=True, blank=True)
    points = models.IntegerField("점수")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "점수 이벤트"
        verbose_name_plural = "점수 이벤트"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "kind", "object_id"], name="unique_reputation_event"
            ),
        ]
        indexes = [
            models.Index(fields=["kind", "object_id"], name="gamification_event_obj_idx"),
        ]

    def __str__(self):
        return f"user {self.user_id} {self.kind}:{self.object_id} {self.points:+d}"


class Attendance(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attendances"
    )
    date = models.DateField("출석일")

    class Meta:
        verbose_name = "출석"
        verbose_name_plural = "출석"
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(fields=["user", "date"], name="unique_attendance_per_day"),
        ]

    def __str__(self):
        return f"user {self.user_id} @ {self.date.isoformat()}"
