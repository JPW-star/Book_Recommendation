import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')
django.setup()

from threads.models import Thread
from books.models import Book
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

def test_optional_fields():
    User = get_user_model()
    user = User.objects.first()
    book = Book.objects.first()
    
    print("--- 1. Thread Creation Test (without like_users) ---")
    try:
        new_thread = Thread.objects.create(
            user=user,
            book=book,
            title="Optional Field Test",
            content="Testing if like_users is optional."
        )
        # ManyToManyField는 save() 시점에 검증되지 않지만, blank=True는 폼/어드민 검증에 영향
        new_thread.full_clean() 
        print(f"SUCCESS: Thread '{new_thread.title}' created successfully.")
    except Exception as e:
        print(f"FAILURE: Thread creation failed: {e}")

    print("\n--- 2. Book Detail Check (blank=True) ---")
    try:
        # 기존 책의 유효성 검사 (like_users가 blank=True인지 확인)
        book.full_clean()
        print(f"SUCCESS: Book '{book.title}' validation passed.")
    except ValidationError as e:
        print(f"FAILURE: Book validation failed: {e}")

    print("\n--- 3. User Followings Check (blank=True) ---")
    try:
        user.full_clean()
        print(f"SUCCESS: User '{user.username}' validation passed.")
    except ValidationError as e:
        print(f"FAILURE: User validation failed: {e}")

    # Cleanup test data
    if 'new_thread' in locals():
        new_thread.delete()
        print("\nCleanup: Test thread deleted.")

if __name__ == "__main__":
    test_optional_fields()
