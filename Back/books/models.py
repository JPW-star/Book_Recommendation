from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Category(models.Model):
    name = models.CharField("이름", max_length=50, unique=True)
    slug = models.SlugField("슬러그", max_length=50, unique=True, allow_unicode=True)
    order = models.PositiveSmallIntegerField("정렬 순서", default=0)

    class Meta:
        verbose_name = "카테고리"
        verbose_name_plural = "카테고리"
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField("제목", max_length=300)
    subtitle = models.CharField("부제", max_length=300, blank=True)
    author = models.CharField("저자", max_length=300)
    publisher = models.CharField("출판사", max_length=100, blank=True)
    description = models.TextField("소개", blank=True)
    isbn13 = models.CharField("ISBN13", max_length=13, unique=True)
    cover = models.URLField("표지", max_length=500, blank=True)
    pubdate = models.DateField("출간일", null=True, blank=True)
    customer_review_rank = models.PositiveSmallIntegerField(
        "알라딘 평점", default=0, validators=[MaxValueValidator(10)]
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="books", verbose_name="카테고리"
    )
    is_featured = models.BooleanField("메인 추천", default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "도서"
        verbose_name_plural = "도서"
        indexes = [
            models.Index(fields=["title"], name="books_book_title_idx"),
            models.Index(fields=["author"], name="books_book_author_idx"),
            models.Index(
                fields=["category", "-customer_review_rank"], name="books_book_cat_rank_idx"
            ),
            models.Index(fields=["pubdate"], name="books_book_pubdate_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(customer_review_rank__lte=10), name="book_review_rank_0_10"
            ),
        ]

    def __str__(self):
        return self.title


class ShelfEntry(models.Model):
    """A book on a user's shelf (서재) with optional 1..5 rating."""

    class Status(models.TextChoices):
        WISH = "WISH", "읽고 싶은"
        READING = "READING", "읽는 중"
        READ = "READ", "다 읽음"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shelf"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="shelf_entries")
    status = models.CharField("상태", max_length=10, choices=Status.choices)
    rating = models.PositiveSmallIntegerField(
        "별점",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    started_at = models.DateField("읽기 시작", null=True, blank=True)
    finished_at = models.DateField("다 읽은 날", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "서재 항목"
        verbose_name_plural = "서재 항목"
        constraints = [
            models.UniqueConstraint(fields=["user", "book"], name="unique_shelf_entry"),
            models.CheckConstraint(
                condition=Q(rating__isnull=True) | Q(rating__gte=1, rating__lte=5),
                name="shelf_rating_1_5",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "status", "-updated_at"], name="books_shelf_user_status_idx"
            ),
            # covering index for the per-book stats subqueries (shelf_count, rating_count,
            # rating_avg in books.selectors.with_book_stats)
            models.Index(fields=["book", "rating"], name="books_shelf_book_rating_idx"),
        ]

    def __str__(self):
        return f"{self.user_id}:{self.book_id} {self.status}"
