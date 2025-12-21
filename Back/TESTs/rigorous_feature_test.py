from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from books.models import Book, Category
from threads.models import Thread, Comment
from rest_framework import status
import json

User = get_user_model()

class RigorousFeatureTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        # 1. 유저 생성
        cls.user1 = User.objects.create_user(username='tester1', password='password123', email='tester1@test.com')
        cls.user2 = User.objects.create_user(username='tester2', password='password123', email='tester2@test.com')
        
        # 2. 기초 데이터 생성
        cls.category = Category.objects.create(name='소설')
        cls.book = Book.objects.create(
            title='테스트 도서',
            author='작가',
            description='설명',
            isbn13='9780000000000',
            cover='http://example.com/c.jpg',
            pubdate='2023-01-01',
            publisher='출판사',
            category=cls.category
        )
        
        # 3. 유저1의 활동 생성 (마이페이지 테스트용)
        cls.thread = Thread.objects.create(
            book=cls.book,
            user=cls.user1,
            title='유저1의 글',
            content='내용'
        )
        cls.comment = Comment.objects.create(
            thread=cls.thread,
            user=cls.user1,
            content='유저1의 댓글'
        )
        cls.user1.liked_books.add(cls.book)

    def setUp(self):
        self.client = Client()

    def test_mypage_data_structure_full(self):
        """[마이페이지] 데이터 구조 및 역참조 필드 엄밀 테스트"""
        self.client.force_login(self.user1)
        url = reverse('accounts:profile', kwargs={'username': self.user1.username})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        
        # 필수 키 존재 확인
        expected_keys = ['id', 'username', 'email', 'followings', 'followers', 'threads', 'comments', 'liked_books', 'liked_threads']
        for key in expected_keys:
            self.assertIn(key, data, f"마이페이지 데이터에 '{key}' 필드가 없습니다.")
        
        # 역참조 데이터 정확도 확인
        self.assertEqual(len(data['threads']), 1, "작성한 게시글 개수가 일치하지 않습니다.")
        self.assertEqual(len(data['comments']), 1, "작성한 댓글 개수가 일치하지 않습니다.")
        self.assertEqual(data['liked_books'][0], self.book.pk, "좋아요 한 도서 ID가 일치하지 않습니다.")

    def test_mypage_empty_activity(self):
        """[마이페이지] 활동이 없는 유저의 응답 테스트 (Edge Case)"""
        self.client.force_login(self.user2)
        url = reverse('accounts:profile', kwargs={'username': self.user2.username})
        response = self.client.get(url)
        
        data = response.json()
        self.assertEqual(data['threads'], [], "활동 없는 유저의 threads는 빈 리스트여야 합니다.")
        self.assertEqual(data['comments'], [], "활동 없는 유저의 comments는 빈 리스트여야 합니다.")
        self.assertEqual(data['liked_books'], [], "활동 없는 유저의 liked_books는 빈 리스트여야 합니다.")

    def test_book_like_security(self):
        """[도서 좋아요] 보안 정책 테스트 (비로그인 접근 차단)"""
        url = reverse('books:book_likes', kwargs={'book_pk': self.book.pk})
        response = self.client.post(url)
        
        # 401 또는 403 반환 확인
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

    def test_book_like_toggle_logic(self):
        """[도서 좋아요] 토글 로직 엄밀 테스트 (좋아요 -> 취소)"""
        self.client.force_login(self.user2) # 좋아요 기록 없는 유저
        url = reverse('books:book_likes', kwargs={'book_pk': self.book.pk})
        
        # 1. 처음 누름 (좋아요)
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['liked'], "처음 클릭 시 liked는 True여야 합니다.")
        self.assertTrue(self.book.like_users.filter(pk=self.user2.pk).exists(), "DB에 좋아요가 반영되지 않았습니다.")
        
        # 2. 다시 누름 (취소)
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.json()['liked'], "다시 클릭 시 liked는 False여야 합니다.")
        self.assertFalse(self.book.like_users.filter(pk=self.user2.pk).exists(), "DB에서 좋아요가 삭제되지 않았습니다.")

    def test_book_like_non_existent(self):
        """[도서 좋아요] 존재하지 않는 도서 요청 테스트 (Edge Case)"""
        self.client.force_login(self.user1)
        url = "/api/v1/books/999999/likes/" # 존재하지 않는 PK
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, "존재하지 않는 도서에 대한 요청은 404를 반환해야 합니다.")
