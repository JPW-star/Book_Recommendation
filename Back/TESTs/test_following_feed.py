
import os
import sys
import django

# 1. 경로 및 환경 변수 설정 (Import 전에 해야 함)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')

# 2. Django Setup
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from threads.models import Thread
from books.models import Book, Category

User = get_user_model()

def run_test():
    print("===== Following Feed Test =====")

    # 1. 유저 생성 (A: 나, B: 팔로우 대상, C: 안 팔로우 대상)
    user_a, _ = User.objects.get_or_create(username='tester_a', defaults={'email': 'a@test.com'})
    user_a.set_password('testpass123')
    user_a.save()
    
    user_b, _ = User.objects.get_or_create(username='tester_b', defaults={'email': 'b@test.com'})
    user_b.save()
    
    user_c, _ = User.objects.get_or_create(username='tester_c', defaults={'email': 'c@test.com'})
    user_c.save()
    
    # [Fix] 더미 책 생성 (IntegrityError 방지)
    category, _ = Category.objects.get_or_create(name='기타')
    test_book, _ = Book.objects.get_or_create(
        id=99999, 
        defaults={
            'title': '테스트용 책', 
            'author': '테스트 작가', 
            'category': category,
            'pubdate': '2023-01-01',
            'isbn13': '1234567890123',
            'cover': 'http://test.com/cover.jpg',
            'description': '테스트 설명',
            'publisher': '테스트 출판사'
        }
    )
    
    print("✅ Users & Book Created")

    # 2. 팔로우 설정 (A -> B follow)
    # accounts.models.User에 followings 필드가 있으므로 add 사용
    if not user_a.followings.filter(pk=user_b.pk).exists():
        user_a.followings.add(user_b)
        print("✅ A follows B")
    
    # 3. 글 작성
    Thread.objects.create(user=user_b, title="B의 글", content="B가 쓴 글입니다.", book=test_book)
    Thread.objects.create(user=user_c, title="C의 글", content="C가 쓴 글입니다.", book=test_book)
    print("✅ Threads Created")

    # [Test 1] 비로그인 접근 테스트 (보안)
    client_anon = APIClient()
    response_anon = client_anon.get('/api/v1/threads/following/')
    if response_anon.status_code in [401, 403]:
        print("✅ Security Check Passed: Anonymous access blocked (401/403).")
    else:
        print(f"❌ Security Check Failed: Anonymous access allowed ({response_anon.status_code}).")

    # [Test 2] 로그인 접근 및 데이터 검증
    client = APIClient()
    client.force_authenticate(user=user_a)
    
    response = client.get('/api/v1/threads/following/')
    
    if response.status_code == 200:
        results = response.json()
        print(f"\n📊 Feed Results (Total: {len(results)})")
        
        # Schema Validation
        if len(results) > 0:
            first_item = results[0]
            required_keys = {'id', 'title', 'content', 'user', 'created_at'}
            if required_keys.issubset(first_item.keys()):
                 print("✅ Schema Check Passed: Required fields are present.")
            else:
                 print(f"❌ Schema Check Failed: Missing keys. Found {first_item.keys()}")
        
        found_b = False
        found_c = False
        
        for t in results:
            print(f"- [{t['id']}] {t['title']} (by {t['user']['username'] if isinstance(t['user'], dict) else t['user']})")
            
            if t['title'] == "B의 글":
                found_b = True
            if t['title'] == "C의 글":
                found_c = True
                
        print("\n🔎 Validation:")
        if found_b and not found_c:
            print("✅ Logic Check Passed: Only B's thread is visible.")
        elif found_c:
            print("❌ Logic Check Failed: C's thread (not visible) is found.")
        else:
            print("❌ Logic Check Failed: B's thread is not found.")
            
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.content.decode())

if __name__ == '__main__':
    run_test()
