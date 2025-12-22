
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from books.models import Book, Category
import os
from dotenv import load_dotenv

load_dotenv()

User = get_user_model()

class RealAICallTest(APITestCase):
    def setUp(self):
        # 1. 유저 생성
        self.user = User.objects.create_user(username='real_ai_user', password='password123')
        
        # 2. 카테고리 및 책 데이터 확인/생성
        self.category, _ = Category.objects.get_or_create(name='소설')
        
        # 실제 DB에 책이 부족할 수 있으니 임시 책 생성
        for i in range(5):
            Book.objects.get_or_create(
                title=f"판타지 소설 {i}",
                defaults={
                    'author': '작가',
                    'category': self.category,
                    'isbn13': f'99999999999{i}',
                    'cover': 'http://test.com',
                    'pubdate': '2023-01-01',
                    'publisher': '출판사'
                }
            )
            
        # 3. 유저가 책을 좋아함 (Context)
        books = Book.objects.filter(category=self.category)[:3]
        self.user.liked_books.add(*books)
        
        print(f"\n[SETUP] User likes: {[b.title for b in books]}")

    def test_real_ai_recommendation(self):
        print("\n🚀 [REAL-TEST] AI 실제 호출 시작 (약 10초 대기...)")
        
        self.client.force_authenticate(user=self.user)
        
        payload = {
            "genre": "소설",
            "mood": "신나는", 
            "difficulty": "쉬움",
            "extra_request": "마법이 나오는 이야기"
        }
        
        # 실제 API 호출
        response = self.client.post('/api/v1/recommendations/', payload, format='json')
        
        if response.status_code == 200:
            print("\n✅ AI 응답 수신 성공!")
            results = response.data
            for idx, book in enumerate(results, 1):
                print(f"[{idx}] {book['title']} - {book.get('recommend_reason', 'No Reason')}")
        else:
            print(f"\n❌ 실패: {response.data}")
            
        self.assertEqual(response.status_code, 200)
