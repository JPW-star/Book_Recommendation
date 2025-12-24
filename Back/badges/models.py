from django.db import models
from django.conf import settings

class Badge(models.Model):
    # 배지 코드 (로직용, 예: THREAD_5)
    code = models.CharField(max_length=50, unique=True, help_text="배지 고유 코드")
    
    # 배지 이름 (표시용)
    name = models.CharField(max_length=100, help_text="배지 이름")
    
    # 배지 설명
    description = models.TextField(help_text="배지 설명")
    
    # 이미지는 프론트엔드에서 코드 매핑으로 처리하므로 제거함

    def __str__(self):
        return self.name

class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='user_badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name='user_badges')
    
    # 메타 데이터: 획득 시점
    acquired_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'badge'], name='unique_user_badge')
        ]

    def __str__(self):
        return f"{self.user} - {self.badge}"
