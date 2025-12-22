
import os
import sys
import django
import random

# 상위 폴더(Back)를 모듈 검색 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
# from books.models import Book, Category (setup 이후 임포트해야 함)

# Django 환경 설정
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "book_system.settings")
django.setup()

from books.models import Book, Category # setup 후 import
User = get_user_model()

def verify_real_ai_response():
    print("🚀 [REAL-TEST] LLM 실제 호출 테스트 시작")
    print("--------------------------------------------------")
    
    # 1. 테스트 유저 생성
    username = f"real_tester_{random.randint(1000, 9999)}"
    user = User.objects.create_user(username=username, password='password123')
    
    # 2. '소설' 카테고리의 책 가져오기 (실제 DB 사용)
    novel_books = list(Book.objects.filter(category__name='소설'))
    
    if len(novel_books) < 5:
        print("⚠️ '소설' 카테고리 책이 5권 미만입니다. 테스트를 위해 임시 데이터를 생성합니다.")
        # 데이터가 없을 경우를 대비한 더미 데이터 생성 (필요시)
        cat, _ = Category.objects.get_or_create(name='소설')
        for i in range(5 - len(novel_books)):
            b = Book.objects.create(
                title=f"임시 판타지 소설 {i}", 
                author="작가", 
                category=cat, 
                isbn13=f"999{i}", 
                cover="url", pubdate="2020-01-01", publisher="출판사"
            )
            novel_books.append(b)
            
    # 3. 유저가 무작위 3~5권을 좋아함
    # (효과적인 테스트를 위해, 제목에 특정 키워드가 있는 책을 고르면 좋겠지만, 일단 랜덤으로 갑니다)
    liked_selection = random.sample(novel_books, min(5, len(novel_books)))
    user.liked_books.add(*liked_selection)
    
    liked_titles = [b.title for b in liked_selection]
    print(f"👤 유저({username}) 취향(Liked Books):")
    print(f"   Listening -> {liked_titles}")
    
    # 4. API 클라이언트
    client = APIClient()
    client.force_authenticate(user=user)
    
    payload = {
        "genre": "소설",
        "mood": "흥미진진한", 
        "difficulty": "보통",
        "extra_request": "몰입도 높은 이야기"
    }
    
    print("\n📨 추천 API 요청 전송 중... (약 5~10초 소요)")
    
    try:
        # 실제 호출
        response = client.post('/api/v1/recommendations/', payload, format='json')
        
        if response.status_code == 200:
            print("\n✅ AI 응답 수신 성공!")
            results = response.data
            
            print("\n📚 추천 결과:")
            for idx, book in enumerate(results, 1):
                print(f"[{idx}] {book['title']} (저자: {book['author']})")
                print(f"    💡 이유: {book.get('recommend_reason', '이유 없음')}")
                print("-" * 30)
                
            print("\n🤔 분석: 위 '추천 이유'에 유저가 좋아한 책들과 관련된 맥락이 포함되었는지 확인해보세요.")
        else:
            print(f"❌ 요청 실패 (Status: {response.status_code})")
            print(response.data)
            
    except Exception as e:
        print(f"❌ 에러 발생: {e}")
    finally:
        # 테스트 유저 삭제 (청소)
        user.delete()
        # 임시 생성한 책은... 일단 둡니다 (DB 오염 최소화)

if __name__ == "__main__":
    verify_real_ai_response()
