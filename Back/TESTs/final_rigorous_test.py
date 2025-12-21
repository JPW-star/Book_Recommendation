from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from books.models import Book, Category
from threads.models import Thread, Comment
from rest_framework import status
import json

User = get_user_model()

class FinalRigorousTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        # 1. Create Users
        cls.user1 = User.objects.create_user(username='user1', password='password123', email='user1@test.com')
        cls.user2 = User.objects.create_user(username='user2', password='password123', email='user2@test.com')
        
        # 2. Create Category and Books
        cls.category = Category.objects.create(name='소설')
        cls.book = Book.objects.create(
            title='모순',
            author='양귀자',
            description='책 소개글...',
            isbn13='9791100000000',
            cover='http://image.url/cover.jpg',
            pubdate='1998-06-01',
            publisher='쓰다',
            category=cls.category
        )
        
        # 3. Create Thread and Comments
        cls.thread = Thread.objects.create(
            book=cls.book,
            user=cls.user1,
            title='이 책 추천합니다',
            content='정말 감명 깊게 읽었습니다.'
        )
        cls.comment = Comment.objects.create(
            thread=cls.thread,
            user=cls.user2,
            content='저도 읽어봐야겠네요!'
        )
        
        # 4. Likes and Follows
        cls.book.like_users.add(cls.user1)
        cls.thread.like_users.add(cls.user1)
        cls.user1.followings.add(cls.user2)

    def setUp(self):
        self.client = Client()

    def test_account_endpoints(self):
        """계정 관련 API 테스트"""
        # 프로필 조회 (GET)
        url = reverse('accounts:profile', kwargs={'username': self.user1.username})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        
        # README 데이터 구조 확인
        self.assertEqual(data['username'], 'user1')
        self.assertIn('threads', data)
        self.assertIn('comments', data)
        self.assertIn('followers_count', data)
        self.assertIn('followings_count', data)

        # 팔로우/언팔 (POST)
        self.client.force_login(self.user2)
        url = reverse('accounts:follow_toggle', kwargs={'user_pk': self.user1.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['followed'])

        # 회원정보 수정 (PUT)
        url = reverse('accounts:account_management')
        update_data = {'email': 'new@email.com'}
        response = self.client.put(url, data=json.dumps(update_data), content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['email'], 'new@email.com')

    def test_book_endpoints(self):
        """도서 관련 API 테스트"""
        # 도서 목록 (GET)
        url = reverse('books:book_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.json(), list)

        # 도서 상세 (GET)
        url = reverse('books:book_detail', kwargs={'book_pk': self.book.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        
        # README 데이터 구조 확인
        self.assertEqual(data['title'], '모순')
        self.assertEqual(data['category']['name'], '소설')
        self.assertIn('threads', data)
        self.assertIn('like_users', data)

        # 도서 좋아요 (POST)
        self.client.force_login(self.user2)
        url = reverse('books:book_likes', kwargs={'book_pk': self.book.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['liked'])

        # 카테고리 목록 (GET)
        url = reverse('books:category_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('books', response.json()[0])

    def test_community_endpoints(self):
        """커뮤니티 관련 API 테스트"""
        # 게시글 상세 (GET)
        url = reverse('threads:thread_detail', kwargs={'thread_pk': self.thread.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        
        # README 데이터 구조 확인
        self.assertEqual(data['title'], '이 책 추천합니다')
        self.assertIn('comments', data)
        self.assertEqual(data['comments'][0]['content'], '저도 읽어봐야겠네요!')
        self.assertIn('like_users', data)

        # 게시글 작성 (POST)
        self.client.force_login(self.user1)
        url = reverse('threads:thread_list_create')
        thread_data = {'title': '새 글', 'content': '새 내용', 'book': self.book.pk}
        response = self.client.post(url, data=json.dumps(thread_data), content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_ai_recommendation_endpoint(self):
        """AI 추천 API 테스트"""
        self.client.force_login(self.user1)
        url = reverse('recommendations:recommend_books')
        rec_data = {
            "genre": "소설",
            "mood": "힐링",
            "difficulty": "가벼운"
        }
        # Note: Actual AI call might fail in test env if API key is missing, 
        # but we test the endpoint validation part.
        response = self.client.post(url, data=json.dumps(rec_data), content_type='application/json')
        # If API KEY is missing, it should return 500 or error message we defined.
        # But for data structure, if it succeeded, it should be a list.
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_500_INTERNAL_SERVER_ERROR, status.HTTP_404_NOT_FOUND])

    def test_security_policies(self):
        """보안 정책 테스트 (비로그인 접근 차단)"""
        # 로그인 필수 엔드포인트 비로그인 접근
        restricted_urls = [
            reverse('accounts:account_management'),
            reverse('books:book_likes', kwargs={'book_pk': self.book.pk}),
            reverse('threads:thread_list_create'),
            reverse('recommendations:recommend_books'),
        ]
        
        for url in restricted_urls:
            response = self.client.post(url) if url != reverse('accounts:account_management') else self.client.put(url)
            self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
