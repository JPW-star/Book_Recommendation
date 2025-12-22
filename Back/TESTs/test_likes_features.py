from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from books.models import Book, Category
from django.urls import reverse

User = get_user_model()

class LikeFeatureTests(APITestCase):
    def setUp(self):
        # 1. Setup Data
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.category = Category.objects.create(name='Novel')
        self.book1 = Book.objects.create(
            title='Test Book 1',
            author='Author 1',
            description='Desc 1',
            isbn13='1111111111111',
            cover='http://example.com/1.jpg',
            pubdate='2023-01-01',
            publisher='Pub 1',
            category=self.category,
            customerReviewRank=10
        )
        self.book2 = Book.objects.create(
            title='Test Book 2',
            author='Author 2',
            description='Desc 2',
            isbn13='2222222222222',
            cover='http://example.com/2.jpg',
            pubdate='2023-01-01',
            publisher='Pub 2',
            category=self.category,
            customerReviewRank=5
        )
        
        # URLs
        self.book_list_url = reverse('books:book_list')
        self.top_books_url = reverse('books:top_books')
        self.like_url = lambda pk: reverse('books:book_likes', kwargs={'book_pk': pk})
        self.profile_url = reverse('accounts:profile', kwargs={'username': self.user.username})

    def test_anonymous_user_is_liked_field(self):
        """
        [Edge Case] Anonymous users should see 'is_liked': False for all books.
        """
        response = self.client.get(self.book_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for book_data in response.data:
            self.assertIn('is_liked', book_data)
            self.assertFalse(book_data['is_liked'], "Anonymous user should not have is_liked=True")

    def test_authenticated_user_is_liked_field(self):
        """
        Authenticated users should see correct 'is_liked' status.
        """
        self.client.force_authenticate(user=self.user)

        # Before liking anything
        response = self.client.get(self.book_list_url)
        for book_data in response.data:
            self.assertFalse(book_data['is_liked'], "User hasn't liked anything yet")

        # Manually add a like
        self.book1.like_users.add(self.user)

        # After liking book1
        response = self.client.get(self.book_list_url)
        book1_data = next(b for b in response.data if b['id'] == self.book1.id)
        book2_data = next(b for b in response.data if b['id'] == self.book2.id)

        self.assertTrue(book1_data['is_liked'], "Book1 should be liked")
        self.assertFalse(book2_data['is_liked'], "Book2 should NOT be liked")

    def test_like_toggle_view_logic(self):
        """
        [Interaction] POST to like view should toggle like status and return count.
        """
        self.client.force_authenticate(user=self.user)
        url = self.like_url(self.book1.pk)

        # 1. Like
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['liked'])
        self.assertEqual(response.data['count'], 1)
        self.assertTrue(self.book1.like_users.filter(pk=self.user.pk).exists())

        # 2. Unlike (Toggle)
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['liked'])
        self.assertEqual(response.data['count'], 0)
        self.assertFalse(self.book1.like_users.filter(pk=self.user.pk).exists())

    def test_user_profile_liked_books_serializing(self):
        """
        [Data Structure] User profile should return full book objects for 'liked_books', not just IDs.
        """
        # User likes both books
        self.book1.like_users.add(self.user)
        self.book2.like_users.add(self.user)

        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        liked_books = response.data.get('liked_books')
        
        self.assertIsNotNone(liked_books)
        self.assertEqual(len(liked_books), 2)
        
        # Verify structure of the first liked book
        first_book = liked_books[0]
        self.assertIn('title', first_book, "liked_books should contain book details (title)")
        self.assertIn('cover', first_book, "liked_books should contain book details (cover)")
        # Ensure it's not just an ID
        self.assertIsInstance(first_book, dict)

    def test_top_books_is_liked_context(self):
        """
        [Context Check] top_books view should also pass request context for is_liked to work.
        """
        self.book1.customerReviewRank = 100
        self.book1.save()
        self.book1.like_users.add(self.user)

        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.top_books_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Assuming book1 makes it to top books
        if response.data:
            book_data = next((b for b in response.data if b['id'] == self.book1.id), None)
            if book_data:
                self.assertTrue(book_data['is_liked'], "is_liked should work in top_books view too")

    def test_like_count_field(self):
        """
        [Field Check] 'like_count' should be present in book list and correct.
        """
        # User likes book1
        self.book1.like_users.add(self.user)
        
        # Check list
        response = self.client.get(self.book_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        book1_data = next(b for b in response.data if b['id'] == self.book1.id)
        book2_data = next(b for b in response.data if b['id'] == self.book2.id)
        
        self.assertIn('like_count', book1_data)
        self.assertEqual(book1_data['like_count'], 1)
        self.assertEqual(book2_data['like_count'], 0)

        # Check detail
        detail_url = reverse('books:book_detail', kwargs={'book_pk': self.book1.id})
        detail_response = self.client.get(detail_url)
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertIn('like_count', detail_response.data)
        self.assertEqual(detail_response.data['like_count'], 1)

    def test_category_simple_serializer_structure(self):
        """
        [Data Structure] 'category' field in BookSimpleSerializer (used in liked_books)
        should contain {'id', 'name'} instead of just ID.
        """
        self.book1.like_users.add(self.user)
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        liked_books = response.data.get('liked_books')
        self.assertTrue(len(liked_books) > 0)
        
        target_book = liked_books[0]
        self.assertIn('category', target_book)
        
        category_data = target_book['category']
        self.assertIsInstance(category_data, dict, "Category should be an object, not an ID")
        self.assertIn('id', category_data)
        self.assertIn('name', category_data)
        self.assertEqual(category_data['name'], 'Novel')

from threads.models import Thread

class ThreadLikeTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='threaduser', password='password123')
        self.category = Category.objects.create(name='Novel')
        self.book = Book.objects.create(
            title='Thread Book',
            author='Author',
            description='Desc',
            isbn13='9999999999999',
            cover='http://example.com/cover.jpg',
            pubdate='2023-01-01',
            publisher='Pub',
            category=self.category
        )
        self.thread = Thread.objects.create(
            user=self.user,
            book=self.book,
            title='Test Thread',
            content='Test Content'
        )
        self.thread_list_url = reverse('threads:thread_list_create')
        self.thread_detail_url = reverse('threads:thread_detail', kwargs={'thread_pk': self.thread.pk})
        self.thread_like_url = reverse('threads:thread_likes', kwargs={'thread_pk': self.thread.pk})

    def test_thread_is_liked_field(self):
        """
        [Thread] 'is_liked' and 'like_count' should be correct in list/detail views.
        """
        self.client.force_authenticate(user=self.user)
        
        # 1. Before Like
        res = self.client.get(self.thread_list_url)
        self.assertFalse(res.data[0]['is_liked'])
        self.assertEqual(res.data[0]['like_count'], 0)
        
        # 2. Add Like
        self.thread.like_users.add(self.user)
        
        # 3. After Like (List View)
        res = self.client.get(self.thread_list_url)
        self.assertTrue(res.data[0]['is_liked'])
        self.assertEqual(res.data[0]['like_count'], 1)

        # 4. After Like (Detail View)
        res = self.client.get(self.thread_detail_url)
        self.assertTrue(res.data['is_liked'])
        self.assertEqual(res.data['like_count'], 1)

    def test_thread_like_toggle(self):
        """
        [Thread] POST to like view should toggle status and return updated count.
        """
        self.client.force_authenticate(user=self.user)
        
        # Like
        res = self.client.post(self.thread_like_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(res.data['liked'])
        self.assertEqual(res.data['count'], 1)
        
        # Unlike
        res = self.client.post(self.thread_like_url)
        self.assertFalse(res.data['liked'])
        self.assertEqual(res.data['count'], 0)
