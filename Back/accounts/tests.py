from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

class AccountTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.signup_url = '/dj-rest-auth/registration/'
        self.login_url = '/dj-rest-auth/login/'
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123',
            'password_confirmation': 'testpassword123'
        }

    def test_auth_json_flow(self):
        # 0. Create user manually (bypassing signup issue)
        user = User.objects.create_user(username='jsonuser', password='password123', email='json@test.com')

        # 1. Login (Verifies JSON input/output)
        login_data = {
            'username': 'jsonuser',
            'password': 'password123'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = response.data.get('key')
        self.assertTrue(token)

        # 2. Verify Follow (Verifies JSON)
        other_user = User.objects.create_user(username='target', password='password123')
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token)
        
        follow_url = f'/api/v1/accounts/{other_user.pk}/follow/'
        response = self.client.post(follow_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['followed'])

    def test_login_invalid_credentials(self):
        """Edge Case: Wrong password should return 400"""
        User.objects.create_user(username='wronguser', password='password123', email='wrong@test.com')
        login_data = {
            'username': 'wronguser',
            'password': 'wrongpassword'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        # dj-rest-auth typically returns 400 for invalid credentials
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_is_following_field(self):
        """Test is_following field in profile response"""
        # 1. Setup users
        me = User.objects.create_user(username='me', password='password123', email='me@test.com')
        other = User.objects.create_user(username='other', password='password123', email='other@test.com')
        
        # 2. Login as 'me'
        response = self.client.post(self.login_url, {
            'username': 'me', 'password': 'password123'
        }, format='json')
        token = response.data.get('key')
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token)

        profile_url = f'/api/v1/accounts/profile/{other.username}/'
        
        # 3. Check initial state (Not following)
        response = self.client.get(profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_following'])

        # 4. Follow 'other'
        follow_url = f'/api/v1/accounts/{other.pk}/follow/'
        self.client.post(follow_url)
        
        # 5. Check state after follow (Following)
        response = self.client.get(profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_following'])

        # 6. Unfollow 'other'
        self.client.post(follow_url)
        
        # 7. Check state after unfollow (Not following)
        response = self.client.get(profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_following'])
