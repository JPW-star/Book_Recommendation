from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, MagicMock
from books.models import Book, Category

class RecommendationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = '/api/v1/recommendations/'
        
        # 카테고리 및 도서 데이터 생성
        self.category = Category.objects.create(name='소설')
        self.books = []
        for i in range(5):
            book = Book.objects.create(
                title=f"테스트 소설 {i}",
                author=f"작가 {i}",
                category=self.category,
                customerReviewRank=10-i,
                isbn13=f"123456789012{i}",
                cover="http://example.com/cover.jpg",
                description="테스트 설명",
                pubdate="2023-01-01",
                publisher="테스트출판사"
            )
            self.books.append(book)

    @patch('recommendations.views.OpenAI')
    @patch('recommendations.views.os.getenv')
    def test_recommendation_success(self, mock_getenv, mock_openai):
        """AI 추천이 정상적으로 동작하고 DB의 책을 반환하는지 테스트"""
        # 1. 환경변수 및 OpenAI 모킹
        mock_getenv.return_value = 'fake-api-key'
        
        # 2. AI 응답 모킹 (우리 DB에 있는 '테스트 소설 0'을 추천하도록 설정)
        mock_response = MagicMock()
        mock_response.choices[0].message.content = '''
        {
            "recommendations": [
                {"title": "테스트 소설 0", "reason": "강력 추천합니다."}
            ]
        }
        '''
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # 3. API 호출
        data = {
            "genre": "소설",
            "mood": "힐링",
            "difficulty": "보통"
        }
        response = self.client.post(self.url, data, format='json')
        
        # 디버깅 출력
        if response.status_code != 200:
            print(f"Test Failed! Status: {response.status_code}, Data: {response.data}")

        # 4. 검증
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], "테스트 소설 0")
        self.assertEqual(response.data[0]['recommend_reason'], "강력 추천합니다.")

    @patch('recommendations.views.OpenAI')
    @patch('recommendations.views.os.getenv')
    def test_fallback_mechanism(self, mock_getenv, mock_openai):
        """AI가 엉뚱한 책을 추천했을 때 폴백(인기 도서) 로직 작동 테스트"""
        mock_getenv.return_value = 'fake-api-key'
        
        mock_response = MagicMock()
        # DB에 없는 엉뚱한 제목 반환
        mock_response.choices[0].message.content = '''
        {
            "recommendations": [
                {"title": "없는 책", "reason": "이 책은 없습니다."}
            ]
        }
        '''
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        data = {"genre": "소설"}
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 폴백으로 인기 도서 3권이 반환되어야 함 (setUp에서 5권 만듦)
        self.assertEqual(len(response.data), 3)
        # 랭킹 1위(ReviewRank 10)인 '테스트 소설 0'이 포함되어야 함
        self.assertEqual(response.data[0]['title'], "테스트 소설 0")

    @patch('recommendations.views.os.getenv')
    def test_missing_api_key(self, mock_getenv):
        """API 키가 없을 때 적절한 에러를 반환하는지 테스트"""
        mock_getenv.return_value = "" # 키 없음 설정 (None이 아니라 빈 문자열이어야 strip() 가능)
        
        response = self.client.post(self.url, {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn("error", response.data)
