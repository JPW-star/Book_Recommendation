import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')
django.setup()

from django.contrib.auth import get_user_model
from books.models import Book
from threads.models import Thread
from badges.models import Badge, UserBadge
from django.utils import timezone

User = get_user_model()

def create_users():
    # 0. Ensure required badges exist
    att10_badge, _ = Badge.objects.get_or_create(
        code='ATTENDANCE_10',
        defaults={
            'name': '10일의 꾸준함',
            'description': '10회 출석을 달성하였습니다.'
        }
    )

    password = 'password123'
    book = Book.objects.first()
    if not book:
        print("❌ No books found. Please seed data first.")
        return

    # 1. User: boguem
    u1, created = User.objects.get_or_create(username='boguem', defaults={'email': 'boguem@example.com'})
    u1.set_password(password)
    # Forced attributes
    u1.reputation = 1000
    u1.rank = 'R5'
    u1.attendance_count = 10
    u1.save()
    
    # Create 4 threads for boguem
    Thread.objects.filter(user=u1).delete()
    for i in range(1, 5):
        Thread.objects.create(
            user=u1,
            book=book,
            title=f"boguem의 기록 #{i}",
            content=f"이것은 boguem의 {i}번째 기록입니다."
        )
    
    # Give attendance badge
    UserBadge.objects.get_or_create(user=u1, badge=att10_badge)
    
    print(f"✅ User 'boguem' created/updated (Rank 5, 4 Threads, 10 Attendance + Badge)")

    # 2. User: elffy
    u2, created = User.objects.get_or_create(username='elffy', defaults={'email': 'elffy@example.com'})
    u2.set_password(password)
    # Forced attributes
    u2.reputation = 50
    u2.rank = 'R2'
    u2.save()

    print(f"✅ User 'elffy' created/updated (Rank 2)")

if __name__ == "__main__":
    create_users()
