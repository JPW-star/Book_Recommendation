from django.dispatch import receiver
from django.db.models.signals import post_save
from threads.models import Thread
from django.contrib.auth import get_user_model
from django.conf import settings
from .models import Badge, UserBadge
from accounts.models import Notification

User = get_user_model()

BADGE_THREAD_5 = 'THREAD_5'
BADGE_ATTENDANCE_10 = 'ATTENDANCE_10'

# 1. 스레드 작성 배지 로직 (스레드 생성 시 트리거)
@receiver(post_save, sender=Thread)
def check_thread_badge(sender, instance, created, **kwargs):
    """
    유저가 스레드를 작성할 때마다 호출되어, 총 작성 수를 확인하고 배지를 수여합니다.
    """
    if created:
        user = instance.user
        thread_count = user.threads.count()
        
        # 5개 이상 작성 시 'THREAD_5' 배지 수여
        if thread_count >= 5:
            try:
                badge = Badge.objects.get(code=BADGE_THREAD_5)
                # get_or_create: 이미 가지고 있으면 패스, 없으면 생성 (중복 수여 방지)
                user_badge, created_badge = UserBadge.objects.get_or_create(user=user, badge=badge)
                
                # [Notification] 배지를 새로 획득했을 때만 알림 생성
                if created_badge:
                    Notification.objects.create(
                        user=user,
                        type=Notification.Type.BADGE_ACQUIRED,
                        payload=badge.name
                    )

            except Badge.DoesNotExist:
                # DB에 해당 배지 코드가 존재하지 않는 경우 (Data Migration 확인 필요)
                pass

# 2. 출석 배지 로직 (유저 정보 업데이트 시 트리거)
# [중요] accounts 앱에서 attendance_count를 증가시키고 save()하는 순간 실행됩니다.
# user_logged_in 시그널을 쓰지 않는 이유: 순서 이슈로 인해 count 증가 전 실행될 위험 방지.
@receiver(post_save, sender=User)
def check_attendance_badge(sender, instance, created, **kwargs):
    """
    유저 정보가 저장(업데이트)될 때마다 출석 횟수를 확인하여 배지를 수여합니다.
    """
    user = instance
    
    # 출석 10회 이상 달성 시 'ATTENDANCE_10' 배지 수여
    if user.attendance_count >= 10:
        try:
            badge = Badge.objects.get(code=BADGE_ATTENDANCE_10)
            user_badge, created_badge = UserBadge.objects.get_or_create(user=user, badge=badge)
            
            # [Notification] 배지를 새로 획득했을 때만 알림 생성
            if created_badge:
                Notification.objects.create(
                    user=user,
                    type=Notification.Type.BADGE_ACQUIRED,
                    payload=badge.name
                )
                
        except Badge.DoesNotExist:
            pass
