from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import Notification

User = get_user_model()

class NotificationReadTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # 유저 2명 생성 (내꺼, 남의꺼 테스트용)
        self.user1 = User.objects.create_user(username='user1', password='password')
        self.user2 = User.objects.create_user(username='user2', password='password')
        
        # 알림 생성 (기본값: is_read=False)
        self.noti1 = Notification.objects.create(
            user=self.user1,
            type=Notification.Type.GENERIC,
            payload='Test Notification'
        )
        
        # 로그인 (user1)
        self.client.force_authenticate(user=self.user1)

    def test_notification_read_success(self):
        """내 알림 읽음 처리 성공 테스트"""
        url = reverse('accounts:notification_read', kwargs={'notification_pk': self.noti1.pk})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_read'])
        
        # DB 확인
        self.noti1.refresh_from_db()
        self.assertTrue(self.noti1.is_read)

    def test_notification_read_forbidden(self):
        """남의 알림 읽음 처리 실패 테스트 (권한 없음)"""
        # user2의 알림 생성
        noti2 = Notification.objects.create(
            user=self.user2,
            type=Notification.Type.GENERIC,
            payload='User2 Notification'
        )
        
        # user1이 user2의 알림에 접근 시도
        url = reverse('accounts:notification_read', kwargs={'notification_pk': noti2.pk})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # DB 상태 불변 확인
        noti2.refresh_from_db()
        self.assertFalse(noti2.is_read)

    def test_notification_read_not_found(self):
        """존재하지 않는 알림 요청 시 404 테스트"""
        url = reverse('accounts:notification_read', kwargs={'notification_pk': 9999})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
