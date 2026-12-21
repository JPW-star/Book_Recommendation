"""Create demo data for local development (idempotent).

    python manage.py seed_demo

* 5 demo users (password ``demo1234!``) with bios, favorite categories, shelves and ratings
* threads, comments, likes and follows (through the gamification/notification services, so
  reputation, badges and notifications look real)
* 1 pending report
* staff account ``admin`` / ``admin1234!``

Requires books (run ``import_books`` first). Refuses to run unless DEBUG is on (or --force).
"""

from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import Follow, User
from books.models import Book, Category, ShelfEntry
from core.utils import josa
from gamification import services as gamification
from moderation.models import Report
from notifications.models import Notification
from notifications.services import notify
from threads.models import Comment, Thread, ThreadLike

DEMO_PASSWORD = "demo1234!"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin1234!"

# username, bio, favorite category names
DEMO_USERS = [
    ("minji", "주말마다 소설 한 권씩 읽는 직장인이에요.", ["소설", "시/에세이"]),
    ("seojun", "경제·경영서로 세상을 공부합니다.", ["경제/경영", "자기계발"]),
    ("jiwoo", "SF와 과학책을 좋아하는 대학원생", ["과학/IT", "소설"]),
    ("hayoon", "에세이와 시를 모으는 중입니다.", ["시/에세이", "인문/사회/역사"]),
    ("doyun", "만화도 웹툰도 다 책이다!", ["만화/웹툰", "소설"]),
]

THREAD_TEMPLATES = [
    (
        "오래 기억에 남을 책",
        "마지막 장을 덮고 한참 동안 여운이 남았어요. {title_eun} 천천히 다시 읽고 싶습니다.",
    ),
    (
        "생각이 많아지는 밤에",
        "{title_eul} 읽으며 밑줄을 정말 많이 그었어요. 특히 중반부가 인상적이었습니다.",
    ),
]
COMMENTS = [
    "저도 이 책 정말 좋았어요!",
    "리뷰 보고 서재에 담았습니다.",
    "중반부 공감합니다. 다시 읽어보고 싶네요.",
]


class Command(BaseCommand):
    help = "개발용 데모 데이터를 만듭니다 (여러 번 실행해도 안전)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force", action="store_true", help="DEBUG=False 환경에서도 강제로 실행"
        )

    def handle(self, *args, **options):
        if not settings.DEBUG and not options["force"]:
            raise CommandError(
                "seed_demo는 개발 환경(DEBUG=True) 전용입니다. --force로 강제할 수 있습니다."
            )
        if not Book.objects.exists():
            raise CommandError("도서가 없습니다. 먼저 import_books를 실행하세요.")

        with transaction.atomic():
            admin = self._ensure_admin()
            users = [self._ensure_user(name, bio, cats) for name, bio, cats in DEMO_USERS]
            self._seed_shelves(users)
            threads = self._seed_threads(users)
            comments = self._seed_comments(users, threads)
            self._seed_likes(users, threads)
            self._seed_follows(users)
            self._seed_report(users, comments)

        self.stdout.write(
            self.style.SUCCESS(
                f"데모 데이터 준비 완료: 사용자 {len(users)}명(비밀번호 {DEMO_PASSWORD}), "
                f"스레드 {Thread.objects.filter(user__in=users).count()}개, "
                f"관리자 {admin.username}/{ADMIN_PASSWORD}"
            )
        )

    # ------------------------------------------------------------------
    def _ensure_admin(self) -> User:
        admin, created = User.objects.get_or_create(
            username=ADMIN_USERNAME,
            defaults={"email": "admin@example.com", "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password(ADMIN_PASSWORD)
            admin.save(update_fields=["password"])
        elif not admin.is_staff:
            admin.is_staff = True
            admin.save(update_fields=["is_staff"])
        return admin

    def _ensure_user(self, username: str, bio: str, category_names: list[str]) -> User:
        user, created = User.objects.get_or_create(
            username=username, defaults={"email": f"{username}@example.com", "bio": bio}
        )
        if created:
            user.set_password(DEMO_PASSWORD)
            user.save(update_fields=["password"])
            user.favorite_categories.set(Category.objects.filter(name__in=category_names))
        return user

    def _books_for(self, user: User, count: int, offset: int = 0) -> list[Book]:
        """Deterministic picks from the user's favorite categories (all books as fallback)."""
        category_ids = list(user.favorite_categories.values_list("id", flat=True))
        ordering = ("-customer_review_rank", "id")
        books = list(
            Book.objects.filter(category_id__in=category_ids).order_by(*ordering)[
                offset : offset + count
            ]
        )
        if len(books) < count:
            books = list(Book.objects.order_by(*ordering)[offset : offset + count])
        return books

    def _seed_shelves(self, users: list[User]) -> None:
        today = timezone.localdate()
        plan = [
            (ShelfEntry.Status.READ, 5),
            (ShelfEntry.Status.READ, 4),
            (ShelfEntry.Status.READING, None),
            (ShelfEntry.Status.WISH, None),
            (ShelfEntry.Status.WISH, None),
        ]
        for index, user in enumerate(users):
            books = self._books_for(user, len(plan), offset=index * 2)
            for day, (book, (status, rating)) in enumerate(zip(books, plan, strict=False)):
                finished = today - timedelta(days=day + 1) if status == "READ" else None
                started = today - timedelta(days=day + 10) if status != "WISH" else None
                ShelfEntry.objects.get_or_create(
                    user=user,
                    book=book,
                    defaults={
                        "status": status,
                        "rating": rating,
                        "started_at": started,
                        "finished_at": finished,
                    },
                )
            gamification.on_shelf_changed(user)

    def _seed_threads(self, users: list[User]) -> list[Thread]:
        threads = []
        for index, user in enumerate(users):
            books = self._books_for(user, len(THREAD_TEMPLATES), offset=index * 2)
            for book, (title, body) in zip(books, THREAD_TEMPLATES, strict=False):
                thread, created = Thread.objects.get_or_create(
                    user=user,
                    book=book,
                    title=f"{title} - {book.title[:40]}",
                    defaults={
                        "content": body.format(
                            title_eun=josa(book.title, "은/는"), title_eul=josa(book.title, "을/를")
                        ),
                        "read_date": timezone.localdate() - timedelta(days=3),
                    },
                )
                if created:
                    gamification.on_thread_created(thread)
                threads.append(thread)
        return threads

    def _seed_comments(self, users: list[User], threads: list[Thread]) -> list[Comment]:
        comments = []
        for index, thread in enumerate(threads):
            commenter = users[(index + 1) % len(users)]
            if commenter.pk == thread.user_id:
                commenter = users[(index + 2) % len(users)]
            content = COMMENTS[index % len(COMMENTS)]
            comment, created = Comment.objects.get_or_create(
                thread=thread, user=commenter, content=content
            )
            if created:
                gamification.on_comment_created(comment)
                notify(
                    thread.user,
                    Notification.Type.THREAD_COMMENT,
                    actor=commenter,
                    thread=thread,
                    comment=comment,
                )
            comments.append(comment)
        return comments

    def _seed_likes(self, users: list[User], threads: list[Thread]) -> None:
        for index, thread in enumerate(threads):
            for liker in users[: (index % 3) + 1]:
                if liker.pk == thread.user_id:
                    continue
                _, created = ThreadLike.objects.get_or_create(user=liker, thread=thread)
                if created:
                    gamification.on_thread_liked(thread, liker)
                    notify(thread.user, Notification.Type.THREAD_LIKE, actor=liker, thread=thread)

    def _seed_follows(self, users: list[User]) -> None:
        for index, follower in enumerate(users):
            for following in (users[(index + 1) % len(users)], users[(index + 2) % len(users)]):
                _, created = Follow.objects.get_or_create(follower=follower, following=following)
                if created:
                    gamification.on_follow(follower, following)
                    notify(following, Notification.Type.FOLLOW, actor=follower)

    def _seed_report(self, users: list[User], comments: list[Comment]) -> None:
        if not comments:
            return
        comment = comments[0]
        reporter = next(u for u in users if u.pk not in (comment.user_id, comment.thread.user_id))
        Report.objects.get_or_create(
            reporter=reporter,
            comment=comment,
            defaults={"reason": Report.Reason.SPAM, "detail": "데모 신고입니다."},
        )
