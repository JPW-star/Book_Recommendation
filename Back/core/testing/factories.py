"""factory-boy factories for every model. Import from tests only.

Factories write rows directly: they do NOT call gamification/notification services, so
reputation, badges and notifications stay untouched unless a test calls a service.
"""

import factory
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from factory.django import DjangoModelFactory, Password

from accounts.models import Follow, User
from books.models import Book, Category, ShelfEntry
from gamification.models import Attendance, Badge, ReputationEvent, UserBadge
from moderation.models import Report
from notifications.models import Notification
from recommendations.models import RecommendationFeedback, RecommendationLog
from threads.models import Comment, Thread, ThreadLike

DEFAULT_PASSWORD = "testpass123!"


# ---------------------------------------------------------------------------
# accounts
# ---------------------------------------------------------------------------
class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    password = Password(DEFAULT_PASSWORD)
    bio = ""


class StaffUserFactory(UserFactory):
    username = factory.Sequence(lambda n: f"staff{n}")
    is_staff = True


class GoogleUserFactory(UserFactory):
    """Google-only account: linked ``google_sub`` and no usable password."""

    username = factory.Sequence(lambda n: f"guser{n}")
    google_sub = factory.Sequence(lambda n: f"google-sub-{n}")
    password = factory.LazyFunction(lambda: make_password(None))


class FollowFactory(DjangoModelFactory):
    class Meta:
        model = Follow

    follower = factory.SubFactory(UserFactory)
    following = factory.SubFactory(UserFactory)


# ---------------------------------------------------------------------------
# books
# ---------------------------------------------------------------------------
class CategoryFactory(DjangoModelFactory):
    class Meta:
        model = Category
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"카테고리{n}")
    slug = factory.Sequence(lambda n: f"category-{n}")
    order = factory.Sequence(lambda n: n)


class BookFactory(DjangoModelFactory):
    class Meta:
        model = Book

    title = factory.Sequence(lambda n: f"테스트 도서 {n}")
    subtitle = ""
    author = factory.Sequence(lambda n: f"저자{n}")
    publisher = "테스트출판사"
    description = "테스트용 도서 소개입니다."
    isbn13 = factory.Sequence(lambda n: f"979{n:010d}")
    cover = factory.Sequence(
        lambda n: f"https://image.aladin.co.kr/product/1/{n}/cover500/test{n}.jpg"
    )
    pubdate = factory.LazyFunction(lambda: timezone.localdate())
    customer_review_rank = 8
    category = factory.SubFactory(CategoryFactory)
    is_featured = False


class ShelfEntryFactory(DjangoModelFactory):
    class Meta:
        model = ShelfEntry

    user = factory.SubFactory(UserFactory)
    book = factory.SubFactory(BookFactory)
    status = ShelfEntry.Status.WISH
    rating = None


# ---------------------------------------------------------------------------
# threads
# ---------------------------------------------------------------------------
class ThreadFactory(DjangoModelFactory):
    class Meta:
        model = Thread

    user = factory.SubFactory(UserFactory)
    book = factory.SubFactory(BookFactory)
    title = factory.Sequence(lambda n: f"스레드 제목 {n}")
    content = "스레드 본문입니다."
    read_date = None
    is_hidden = False


class ThreadLikeFactory(DjangoModelFactory):
    class Meta:
        model = ThreadLike

    user = factory.SubFactory(UserFactory)
    thread = factory.SubFactory(ThreadFactory)


class CommentFactory(DjangoModelFactory):
    class Meta:
        model = Comment

    thread = factory.SubFactory(ThreadFactory)
    user = factory.SubFactory(UserFactory)
    content = factory.Sequence(lambda n: f"댓글 {n}")
    is_hidden = False


# ---------------------------------------------------------------------------
# moderation
# ---------------------------------------------------------------------------
class ReportFactory(DjangoModelFactory):
    """Targets a thread by default; pass ``thread=None, comment=...`` for comment reports."""

    class Meta:
        model = Report

    reporter = factory.SubFactory(UserFactory)
    thread = factory.SubFactory(ThreadFactory)
    comment = None
    reason = Report.Reason.SPAM
    detail = ""
    status = Report.Status.PENDING


# ---------------------------------------------------------------------------
# gamification
# ---------------------------------------------------------------------------
class BadgeFactory(DjangoModelFactory):
    """Seeded badges exist via migration; this makes extra ones with unique codes."""

    class Meta:
        model = Badge
        django_get_or_create = ("code",)

    code = factory.Sequence(lambda n: f"TEST_BADGE_{n}")
    name = factory.Sequence(lambda n: f"테스트 배지 {n}")
    description = "테스트 배지"
    icon = "*"
    rule = Badge.Rule.THREAD_COUNT
    threshold = 1


class UserBadgeFactory(DjangoModelFactory):
    class Meta:
        model = UserBadge

    user = factory.SubFactory(UserFactory)
    badge = factory.SubFactory(BadgeFactory)


class ReputationEventFactory(DjangoModelFactory):
    class Meta:
        model = ReputationEvent

    user = factory.SubFactory(UserFactory)
    kind = ReputationEvent.Kind.THREAD
    object_id = factory.Sequence(lambda n: n + 1)
    points = 10


class AttendanceFactory(DjangoModelFactory):
    class Meta:
        model = Attendance

    user = factory.SubFactory(UserFactory)
    date = factory.LazyFunction(lambda: timezone.localdate())


# ---------------------------------------------------------------------------
# notifications
# ---------------------------------------------------------------------------
class NotificationFactory(DjangoModelFactory):
    class Meta:
        model = Notification

    recipient = factory.SubFactory(UserFactory)
    actor = factory.SubFactory(UserFactory)
    type = Notification.Type.FOLLOW
    thread = None
    comment = None
    payload = factory.LazyFunction(dict)
    is_read = False


# ---------------------------------------------------------------------------
# recommendations
# ---------------------------------------------------------------------------
class RecommendationLogFactory(DjangoModelFactory):
    class Meta:
        model = RecommendationLog

    user = factory.SubFactory(UserFactory)
    params = factory.LazyFunction(lambda: {"category": 1, "mood": "calm", "difficulty": "easy"})
    expanded_query = ""
    source = RecommendationLog.Source.FALLBACK
    book_ids = factory.LazyFunction(list)
    reasons = factory.LazyFunction(dict)
    latency_ms = 0
    prompt_version = "v1"


class RecommendationFeedbackFactory(DjangoModelFactory):
    class Meta:
        model = RecommendationFeedback

    log = factory.SubFactory(RecommendationLogFactory)
    user = factory.SelfAttribute("log.user")
    book = factory.SubFactory(BookFactory)
    value = RecommendationFeedback.Value.UP
