from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q
from django.db.models.functions import Lower


class User(AbstractUser):
    class Rank(models.TextChoices):
        R1 = "R1", "씨앗"
        R2 = "R2", "새싹"
        R3 = "R3", "잎새"
        R4 = "R4", "꽃봉오리"
        R5 = "R5", "꽃"

    email = models.EmailField("이메일", blank=True)
    bio = models.CharField("소개", max_length=300, blank=True)
    google_sub = models.CharField("구글 계정 ID", max_length=64, unique=True, null=True, blank=True)
    reputation = models.PositiveIntegerField("활동 점수", default=0)
    rank = models.CharField("등급", max_length=2, choices=Rank.choices, default=Rank.R1)
    favorite_categories = models.ManyToManyField(
        "books.Category", verbose_name="관심 장르", blank=True, related_name="fans"
    )
    attendance_count = models.PositiveIntegerField("누적 출석", default=0)

    REQUIRED_FIELDS = ["email"]

    class Meta:
        verbose_name = "사용자"
        verbose_name_plural = "사용자"
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                condition=~Q(email=""),
                name="accounts_user_email_ci_unique",
                violation_error_message="이미 사용 중인 이메일입니다.",
            ),
        ]
        indexes = [models.Index(fields=["-reputation"], name="accounts_user_reputation_idx")]

    def __str__(self):
        return self.username


class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following_rels")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="follower_rels")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "팔로우"
        verbose_name_plural = "팔로우"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["follower", "following"], name="unique_follow"),
            models.CheckConstraint(condition=~Q(follower=F("following")), name="follow_not_self"),
        ]

    def __str__(self):
        return f"{self.follower_id} -> {self.following_id}"
