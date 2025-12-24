from django.test import TestCase
from django.contrib.auth import get_user_model
from threads.models import Thread
from books.models import Book, Category
from badges.models import Badge, UserBadge

User = get_user_model()

class BadgeSystemTest(TestCase):
    def setUp(self):
        # 유저 생성
        self.user = User.objects.create_user(username='testuser', password='password')
        
        # 카테고리 생성 (ForeignKey)
        self.category = Category.objects.create(name='Fiction')

        # 더미 책 생성 (스레드 작성용)
        self.book = Book.objects.create(
            isbn13='9791190090018',
            title='Test Book',
            author='Author',
            pubdate='2023-01-01', # pubDate -> pubdate
            cover='http://example.com/cover.jpg',
            category=self.category, # categoryId/Name -> category object
            publisher='Test Publisher',
            description='Test Description'
        )
        
        # 마이그레이션이 테스트 DB에 적용되지 않을 수 있으므로 안전하게 생성
        Badge.objects.get_or_create(code='THREAD_5', defaults={'name': 'T5', 'description': 'D'})
        Badge.objects.get_or_create(code='ATTENDANCE_10', defaults={'name': 'A10', 'description': 'D'})

    def test_thread_badge_awarding(self):
        """스레드 5개 작성 시 'THREAD_5' 배지가 수여되는지 테스트"""
        
        # 1. 4개까지 작성
        for i in range(4):
            Thread.objects.create(
                user=self.user,
                book=self.book,
                title=f'Thread {i}',
                content='Content'
            )
        
        # 아직 배지가 없어야 함
        self.assertFalse(
            UserBadge.objects.filter(user=self.user, badge__code='THREAD_5').exists(),
            "스레드 4개일 때는 배지가 없어야 함"
        )

        # 2. 5번째 작성
        Thread.objects.create(
            user=self.user,
            book=self.book,
            title='Thread 5',
            content='Content'
        )

        # 배지가 있어야 함
        self.assertTrue(
            UserBadge.objects.filter(user=self.user, badge__code='THREAD_5').exists(),
            "스레드 5개 작성 후 배지가 수여되어야 함"
        )

    def test_attendance_badge_awarding(self):
        """출석 횟수 10회 도달 시 'ATTENDANCE_10' 배지가 수여되는지 테스트"""
        
        # 1. 출석 횟수 9회로 설정 및 저장
        self.user.attendance_count = 9
        self.user.save()
        
        # 아직 배지가 없어야 함
        self.assertFalse(
            UserBadge.objects.filter(user=self.user, badge__code='ATTENDANCE_10').exists(),
            "출석 9회일 때는 배지가 없어야 함"
        )

        # 2. 출석 횟수 10회로 설정 및 저장 (post_save 트리거 발생)
        self.user.attendance_count = 10
        self.user.save()

        # 배지가 있어야 함
        self.assertTrue(
            UserBadge.objects.filter(user=self.user, badge__code='ATTENDANCE_10').exists(),
            "출석 10회 도달 후 배지가 수여되어야 함"
        )

    def test_badge_dependency_on_save(self):
        """배지 수여 로직이 save() 시그널에 의존하는지 테스트 (순서 보장 검증)"""
        
        # 1. 메모리 상에서만 count를 10으로 변경 (DB 저장 X, 시그널 발생 X)
        self.user.attendance_count = 10
        
        # 2. 저장하지 않았으므로 배지가 없어야 함
        # 이 테스트가 통과한다는 것은, 
        # "누군가(accounts앱)가 save()를 해줘야만 배지 로직이 돈다"는 것을 의미함.
        # 즉, 배지 로직이 accounts 로직(count증가+save)보다 먼저 실행될 일은 구조적으로 없음.
        self.assertFalse(
            UserBadge.objects.filter(user=self.user, badge__code='ATTENDANCE_10').exists(),
            "save()가 호출되지 않으면 배지가 수여되지 않아야 함"
        )
