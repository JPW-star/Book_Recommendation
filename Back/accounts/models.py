from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    followings = models.ManyToManyField('self', symmetrical=False, related_name='followers', blank=True)

    # [User Ranking System - MVP + Phase 2]
    reputation = models.IntegerField(default=0, help_text="유저의 활동 점수")
    last_attendance_date = models.DateField(null=True, blank=True, help_text="마지막 출석 날짜")
    attendance_count = models.IntegerField(default=0, help_text="누적 출석 횟수")

    class Rank(models.TextChoices):
        RANK_1 = 'R1', 'Rank 1' # 씨앗
        RANK_2 = 'R2', 'Rank 2' # 새싹
        RANK_3 = 'R3', 'Rank 3' # 잎새
        RANK_4 = 'R4', 'Rank 4' # 꽃봉오리
        RANK_5 = 'R5', 'Rank 5' # 꽃
        
    rank = models.CharField(
        max_length=10, 
        choices=Rank.choices, 
        default=Rank.RANK_1,
        help_text="유저 등급"
    )

class Notification(models.Model):
    class Type(models.TextChoices):
        LEVEL_UP = 'LEVEL_UP', '레벨업'
        BADGE_ACQUIRED = 'BADGE_ACQUIRED', '배지 획득'
        GENERIC = 'GENERIC', '일반'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=Type.choices, default=Type.GENERIC)
    # 메시지 대신 데이터(코드)를 저장하여 프론트에서 유연하게 처리
    payload = models.CharField(max_length=255, help_text="알림 데이터 (예: R2)")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.type}] {self.user.username}: {self.payload}"
