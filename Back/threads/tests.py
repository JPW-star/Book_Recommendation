from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Thread, Comment
from books.models import Book, Category
from datetime import date

User = get_user_model()

class ThreadTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='poster', password='password')
        self.category = Category.objects.create(name='Test Category')
        self.book = Book.objects.create(
            title='Test Book',
            author='Author',
            description='Description',
            isbn13='1234567890123',
            cover='http://example.com/cover.jpg',
            pubdate=date.today(),
            publisher='Publisher',
            category=self.category
        )
        self.thread_url = '/api/v1/threads/'

    def test_create_thread(self):
        self.client.force_authenticate(user=self.user)
        data = {
            'title': 'Hello',
            'content': 'World',
            'book': self.book.id
        }
        response = self.client.post(self.thread_url, data)
        if response.status_code != status.HTTP_201_CREATED:
            print(f"Error: {response.data}")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Thread.objects.count(), 1)
        self.assertEqual(Thread.objects.get().user, self.user)
        self.assertEqual(Thread.objects.get().book, self.book)

    def test_like_thread(self):
        self.client.force_authenticate(user=self.user)
        # Create via model to be faster
        thread = Thread.objects.create(user=self.user, book=self.book, title='Title', content='Content')
        url = f'/api/v1/threads/{thread.id}/likes/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['liked'])

    def test_create_comment(self):
        self.client.force_authenticate(user=self.user)
        thread = Thread.objects.create(user=self.user, book=self.book, title='Title', content='Content')
        url = f'/api/v1/threads/{thread.id}/comments/'
        data = {'content': 'Nice post!'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(thread.comments.count(), 1)
        self.assertEqual(thread.comments.get().content, 'Nice post!')

    def test_create_thread_unauthenticated(self):
        """Edge Case: Creating thread without login should return 401"""
        self.client.logout() # Ensure logged out
        data = {'title': 'Ghost', 'content': 'Writer', 'book': self.book.id}
        response = self.client.post(self.thread_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_multiple_threads_one_book(self):
        """Verify N:1 relationship: Multiple threads can belong to one book"""
        Thread.objects.create(user=self.user, book=self.book, title='Thread 1', content='Content 1')
        Thread.objects.create(user=self.user, book=self.book, title='Thread 2', content='Content 2')
        
        self.assertEqual(self.book.threads.count(), 2)
        self.assertEqual(Thread.objects.filter(book=self.book).count(), 2)

    def test_comment_on_nonexistent_thread(self):
        """Edge Case: Commenting on invalid thread ID should return 404"""
        self.client.force_authenticate(user=self.user)
        url = '/api/v1/threads/99999/comments/'
        data = {'content': 'Ghost comment'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_comment_get_format(self):
        """댓글 GET 요청 시 데이터 형식이 맞는지 확인"""
        thread = Thread.objects.create(user=self.user, book=self.book, title='Title', content='Content')
        Comment.objects.create(thread=thread, user=self.user, content='Test Comment')
        url = f'/api/v1/threads/{thread.id}/comments/'
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        comment = response.data[0]
        self.assertIn('user', comment)
        self.assertIn('username', comment['user'])
        self.assertEqual(comment['user']['username'], 'poster')

    def test_comment_post_unauthenticated(self):
        """댓글 POST 요청은 로그인 시에만 가능한지 확인"""
        thread = Thread.objects.create(user=self.user, book=self.book, title='Title', content='Content')
        url = f'/api/v1/threads/{thread.id}/comments/'
        data = {'content': 'Unauthorized'}
        
        self.client.logout()
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_comment_count(self):
        """comment_count가 댓글의 수를 잘 표시하는지 확인"""
        thread = Thread.objects.create(user=self.user, book=self.book, title='Title', content='Content')
        Comment.objects.create(thread=thread, user=self.user, content='C1')
        Comment.objects.create(thread=thread, user=self.user, content='C2')
        
        # 목록조회 확인
        response_list = self.client.get('/api/v1/threads/')
        # get the thread from list
        thread_in_list = next(t for t in response_list.data if t['id'] == thread.id)
        self.assertEqual(thread_in_list['comment_count'], 2)
        
        # 상세조회 확인
        response_detail = self.client.get(f'/api/v1/threads/{thread.id}/')
        self.assertEqual(response_detail.data['comment_count'], 2)

