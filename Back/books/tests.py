from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from .models import Book, Category

User = get_user_model()

class BookTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='reader', password='password')
        self.category = Category.objects.create(name='Novel')
        self.book = Book.objects.create(
            title='Test Book',
            author='Author One',
            description='Desc',
            isbn13='1234567890123',
            cover='http://example.com/cover.jpg',
            pubdate='2023-01-01',
            publisher='Publisher',
            customerReviewRank=9,
            category=self.category
        )
        self.book_url = '/api/v1/books/'

    def test_get_books(self):
        response = self.client.get(self.book_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Test Book')

    def test_book_like(self):
        self.client.force_authenticate(user=self.user)
        url = f'/api/v1/books/{self.book.id}/likes/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['liked'])
        self.assertTrue(self.book.like_users.filter(pk=self.user.pk).exists())

    def test_like_nonexistent_book(self):
        """Edge Case: Liking a book ID that does not exist should return 404"""
        self.client.force_authenticate(user=self.user)
        url = '/api/v1/books/99999/likes/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
