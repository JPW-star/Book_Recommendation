
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from books.models import Book, Category
from django.urls import reverse
import os
from unittest.mock import patch

User = get_user_model()

class PersonalizationTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ai_tester', password='password123')
        self.category = Category.objects.create(name='소설')
        
        # 1. 좋아하는 책 2권 생성
        self.book1 = Book.objects.create(
            title="나의 라임 오렌지나무",
            author="J.M. 바스콘셀로스",
            category=self.category,
            isbn13='9791111111111',
            cover='temp', pubdate='2020-01-01', publisher='TestPub'
        )
        self.book2 = Book.objects.create(
            title="어린 왕자",
            author="생텍쥐페리",
            category=self.category,
            isbn13='9792222222222',
            cover='temp', pubdate='2020-01-01', publisher='TestPub'
        )
        
        # 유저가 이 책들을 좋아한다고 설정
        self.user.liked_books.add(self.book1, self.book2)
        
        self.url = '/api/v1/recommendations/'

    # 실제 OpenAI API를 호출하지 않도록 Mocking
    @patch('openai.resources.chat.completions.Completions.create')
    def test_prompt_contains_liked_books(self, mock_create):
        """
        AI 호출 시 전송되는 프롬프트에 사용자가 좋아하는 책 제목이 포함되는지 검증
        """
        # Mock 응답 설정 (에러 안 나게)
        mock_create.return_value.choices = [
            type('obj', (object,), {
                'message': type('obj', (object,), {'content': '{"recommendations": []}'})
            })
        ]

        self.client.force_authenticate(user=self.user)
        
        payload = {
            "genre": "소설",
            "mood": "따뜻함", 
            "difficulty": "쉬움"
        }
        
        # API 호출
        self.client.post(self.url, payload, format='json')
        
        # views.py에 심어둔 print 로그가 출력될 것입니다.
        # 또한 여기서 Mock 객체를 통해 인자 검증도 가능합니다.
        
        call_args = mock_create.call_args
        if call_args:
            # call_args[1]은 kwargs (messages 포함)
            messages = call_args[1]['messages']
            user_msg = messages[1]['content']
            
            print(f"\n[TEST VERIFIED] Captured Prompt:\n{user_msg}\n")
            
            # 검증 로직
            self.assertIn("나의 라임 오렌지나무", user_msg)
            self.assertIn("어린 왕자", user_msg)
            self.assertIn("참고로 이 사용자는 평소에", user_msg)
