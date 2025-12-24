from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from threads.models import Thread, Comment

User = get_user_model()

# [포인트 정책]
POINT_THREAD_CREATE = 10
POINT_COMMENT_CREATE = 3

# [랭크 기준] (누적 점수)
RANK_THRESHOLDS = {
    50: User.Rank.RANK_2,   # 새싹
    200: User.Rank.RANK_3,  # 잎새
    500: User.Rank.RANK_4,  # 꽃봉오리
    1000: User.Rank.RANK_5, # 꽃
}

from accounts.models import Notification

def check_level_up(user):
    """
    유저의 reputation을 확인하고 랭크를 업데이트합니다.
    """
    current_score = user.reputation
    current_rank = user.rank
    
    # 도달할 수 있는 가장 높은 랭크 찾기
    target_rank = User.Rank.RANK_1 # 기본: 씨앗
    
    # 임계값을 순회하며 달성 가능한 최대 랭크 확인
    for score, rank_code in sorted(RANK_THRESHOLDS.items()):
        if current_score >= score:
            target_rank = rank_code
        else:
            break
            
    # 랭크 변동이 있을 경우에만 저장
    if current_rank != target_rank:
        user.rank = target_rank
        user.save(update_fields=['rank'])
        
        # [Notification] 레벨업 알림 생성
        Notification.objects.create(
            user=user,
            type=Notification.Type.LEVEL_UP,
            payload=target_rank # 예: 'R2'
        )
        print(f"🎉 [Level Up] User {user.username}: {current_rank} -> {target_rank} (Noti Created)")

@receiver(post_save, sender=Thread)
def point_on_thread_create(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        user.reputation += POINT_THREAD_CREATE
        user.save(update_fields=['reputation'])
        check_level_up(user)

@receiver(post_save, sender=Comment)
def point_on_comment_create(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        user.reputation += POINT_COMMENT_CREATE
        user.save(update_fields=['reputation'])
        check_level_up(user)

# [출석 체크 로직]
from django.contrib.auth.signals import user_logged_in
from django.utils import timezone

POINT_ATTENDANCE = 5

@receiver(user_logged_in)
def check_attendance(sender, request, user, **kwargs):
    today = timezone.now().date()
    
    # 마지막 출석일이 없거나 오늘이 아니면 포인트 지급
    if user.last_attendance_date != today:
        user.reputation += POINT_ATTENDANCE
        user.attendance_count += 1  # 출석 횟수 증가
        user.last_attendance_date = today
        user.save(update_fields=['reputation', 'last_attendance_date', 'attendance_count'])
        
        print(f"📅 [Attendance] User {user.username} checked in! (+{POINT_ATTENDANCE} pts)")
        check_level_up(user)
