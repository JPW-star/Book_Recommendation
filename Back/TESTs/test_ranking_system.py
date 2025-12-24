
import os
import sys
import django

# 1. 경로 및 환경 변수 설정
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')

# 2. Django Setup
django.setup()

from django.contrib.auth import get_user_model
from books.models import Book, Category
from threads.models import Thread, Comment

User = get_user_model()

def run_test():
    print("===== User Ranking System Test (MVP) =====")

    # 1. 테스트 유저 생성 (초기 상태)
    # 기존에 있으면 삭제하고 새로 생성하여 0점부터 시작
    username = 'rank_tester'
    try:
        u = User.objects.get(username=username)
        u.delete()
        print(f"🧹 Existing user '{username}' deleted.")
    except User.DoesNotExist:
        pass
        
    user = User.objects.create_user(username=username, password='password123')
    print(f"✅ User created: {user.username} (Rep: {user.reputation}, Rank: {user.rank})")
    
    # 2. 더미 책 생성 (스레드 작성용)
    category, _ = Category.objects.get_or_create(name='Test Category')
    book, _ = Book.objects.get_or_create(
        id=88888, 
        defaults={
            'title': 'Ranking Test Book', 
            'author': 'Tester', 
            'category': category,
            'pubdate': '2023-01-01',
            'isbn13': '8888888888888',
            'publisher': 'Test Pub',
            'description': 'Test Desc',
            'cover': 'http://test.com/cover.jpg'
        }
    )

    # 3. 스레드 작성 테스트 (+10점)
    print("\n[Step 1] Creating Threads...")
    
    # 목표: 50점 달성 (새싹 R2)
    # 5개 작성 -> 50점
    for i in range(1, 6):
        Thread.objects.create(user=user, book=book, title=f"Thread {i}", content="Content")
        # 시그널은 비동기가 아니므로 즉시 반영됨
        user.refresh_from_db() # DB에서 최신 값 로드
        print(f"  - Thread {i} created. Rep: {user.reputation}, Rank: {user.rank}")
        
    # 검증
    if user.reputation == 50 and user.rank == User.Rank.RANK_2:
        print("🎉 SUCCESS: User reached 50 pts and promoted to RANK_2 (새싹)!")
        
        # [NEW] 알림 생성 검증
        from accounts.models import Notification
        try:
            noti = Notification.objects.filter(user=user, type=Notification.Type.LEVEL_UP).latest('created_at')
            if noti.payload == User.Rank.RANK_2:
                print(f"✅ SUCCESS: Notification created! Type: {noti.type}, Payload: {noti.payload}")
            else:
                print(f"❌ FAILURE: Notification payload mismatch. got {noti.payload}")
        except Notification.DoesNotExist:
            print("❌ FAILURE: Notification NOT created.")
            
    else:
        print(f"❌ FAILURE: Expected 50/R2, but got {user.reputation}/{user.rank}")

    # 4. 댓글 작성 테스트 (+3점)
    print("\n[Step 2] Creating Comment...")
    thread = Thread.objects.first()
    Comment.objects.create(user=user, thread=thread, content="Nice book!")
    user.refresh_from_db()
    print(f"  - Comment created. Rep: {user.reputation}")
    
    if user.reputation == 53:
        print("✅ SUCCESS: Comment points added (+3).")
    else:
        print(f"❌ FAILURE: Expected 53, got {user.reputation}")

    # 5. [Edge Case] 고속 승급 테스트 (Quantum Leap)
    # 0점 유저가 한 번에 1200점을 얻으면 바로 꽃(RANK_5)이 되는가?
    print("\n[Step 3] Quantum Leap Test (0 -> 1200 pts)...")
    
    # 기존 leap_tester 정리
    try:
        User.objects.get(username='leap_tester').delete()
    except User.DoesNotExist:
        pass

    # 새 유저 생성
    leap_user = User.objects.create_user(username='leap_tester', password='pw')
    
    # 강제로 점수 부여 후 체크 로직 호출 (시그널 대신 직접 호출 상황 가정 or 어드민 수정)
    # 실제로는 signals.py의 check_level_up을 직접 import해서 쓸 수 없으므로,
    # save() 시 호출되는 로직이 있거나, 아니면 포인트를 주는 행위를 해야 함.
    # 여기서는 'reputation'을 수정하고 save() 한다고 해서 check_level_up이 자동 호출되지 않음 (models.py에 로직 없으므로).
    # 따라서, signals가 트리거되도록 'Thread'를 만들되, signals 코드를 보면 "+10" 로직이 있음.
    # 테스트를 위해 signals.check_level_up 로직을 검증하고 싶다면, signals 함수를 import 해야 함.
    
    from accounts.signals import check_level_up
    
    leap_user.reputation = 1200
    leap_user.save()
    check_level_up(leap_user) # 수동 트리거 (어드민 액션 가정)
    
    leap_user.refresh_from_db()
    
    if leap_user.rank == User.Rank.RANK_5:
        print(f"🎉 SUCCESS: User jumped to RANK_5 (꽃) immediately! (Rank: {leap_user.rank})")
    else:
        print(f"❌ FAILURE: User failed to jump. Current Rank: {leap_user.rank}")

    # 6. [Phase 2] 출석 체크 테스트 (+5점, 중복 지급 방지)
    print("\n[Step 4] Attendance Check Test...")
    from django.contrib.auth.signals import user_logged_in
    from django.utils import timezone
    
    # 케이스 1: 첫 로그인 (성공)
    initial_rep = leap_user.reputation
    print(f"  - Before Login: Rep {initial_rep}, LastAtt: {leap_user.last_attendance_date}")
    
    # 시그널 강제 발송 (실제 로그인 시뮬레이션)
    user_logged_in.send(sender=User, request=None, user=leap_user)
    leap_user.refresh_from_db()
    
    today = timezone.now().date()
    
    if leap_user.reputation == initial_rep + 5 and leap_user.last_attendance_date == today:
        print(f"✅ SUCCESS: First login points added (+5). Rep: {leap_user.reputation}")
    else:
        print(f"❌ FAILURE: Points not added or date not updated. Rep: {leap_user.reputation}")

    # 케이스 2: 같은 날 재로그인 (중복 지급 방지)
    user_logged_in.send(sender=User, request=None, user=leap_user)
    leap_user.refresh_from_db()
    
    if leap_user.reputation == initial_rep + 5:
        print("✅ SUCCESS: Second login points NOT added (Correct).")
    else:
        print(f"❌ FAILURE: Duplicate points added! Rep: {leap_user.reputation}")

if __name__ == '__main__':
    run_test()
