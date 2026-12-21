"""Book-side output shapes (spec §4.1) and query/input validation for spec §4.4.

Shared contract (imported by threads, recommendations, accounts): ``CategoryOutSerializer``,
``CategoryRefSerializer``, ``BookMiniSerializer`` and ``BookListSerializer``.
``BookListSerializer`` expects a queryset from ``books.selectors.with_book_stats`` (falls back
to 0/None if not annotated).
"""

from decimal import ROUND_HALF_UP, Decimal

from rest_framework import serializers

from core.fields import IdField

from .models import Book, Category, ShelfEntry
from .selectors import BOOK_ORDERINGS, DEFAULT_BOOK_ORDERING, RATING_VALUES


def round_rating(value) -> float | None:
    """Average rating rounded half-up to one decimal (3.25 -> 3.3; plain ``round`` gives 3.2)."""
    if value is None:
        return None
    return float(Decimal(str(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# ---------------------------------------------------------------------------
# output shapes
# ---------------------------------------------------------------------------
class CategoryOutSerializer(serializers.ModelSerializer):
    """``CategoryOut {id, name, slug, book_count}``; ``book_count`` must be annotated."""

    book_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "book_count"]
        read_only_fields = fields


class CategoryRefSerializer(serializers.ModelSerializer):
    """``{id, name}`` reference embedded in book shapes."""

    class Meta:
        model = Category
        fields = ["id", "name"]
        read_only_fields = fields


class BookMiniSerializer(serializers.ModelSerializer):
    """``BookMini {id, title, author, cover}``."""

    class Meta:
        model = Book
        fields = ["id", "title", "author", "cover"]
        read_only_fields = fields


class BookListSerializer(serializers.ModelSerializer):
    """``BookList`` (spec §4.1). Use with ``with_book_stats()`` querysets."""

    category = CategoryRefSerializer(read_only=True)
    rating_avg = serializers.SerializerMethodField()
    rating_count = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "publisher",
            "cover",
            "pubdate",
            "category",
            "customer_review_rank",
            "rating_avg",
            "rating_count",
        ]
        read_only_fields = fields

    def get_rating_avg(self, obj) -> float | None:
        return round_rating(getattr(obj, "rating_avg", None))

    def get_rating_count(self, obj) -> int:
        return getattr(obj, "rating_count", 0) or 0


class ShelfOutSerializer(serializers.ModelSerializer):
    """``ShelfOut {id, status, rating, started_at, finished_at, updated_at}``."""

    class Meta:
        model = ShelfEntry
        fields = ["id", "status", "rating", "started_at", "finished_at", "updated_at"]
        read_only_fields = fields


class ShelfEntrySerializer(ShelfOutSerializer):
    """``ShelfEntry`` = ShelfOut + ``book: BookList``. Use ``selectors.shelf_entries``."""

    book = BookListSerializer(read_only=True)

    class Meta(ShelfOutSerializer.Meta):
        fields = [*ShelfOutSerializer.Meta.fields, "book"]
        read_only_fields = fields


# {"1": n, ..., "5": n}: digit field names can't be class attributes, so build the class.
RatingDistributionSerializer = type(
    "RatingDistributionSerializer",
    (serializers.Serializer,),
    {
        "__doc__": 'Count of shelf ratings per star: ``{"1": n, ..., "5": n}`` (all keys).',
        **{str(value): serializers.IntegerField(read_only=True) for value in RATING_VALUES},
    },
)


class BookDetailSerializer(BookListSerializer):
    """``BookDetail`` = BookList + description fields, counts, rating distribution, my shelf.

    Use with ``selectors.book_detail`` (sets ``rating_distribution`` and ``my_shelf``).
    """

    threads_count = serializers.IntegerField(read_only=True, default=0)
    shelf_count = serializers.IntegerField(read_only=True, default=0)
    rating_distribution = RatingDistributionSerializer(read_only=True)
    my_shelf = ShelfOutSerializer(read_only=True, allow_null=True)

    class Meta(BookListSerializer.Meta):
        fields = [
            *BookListSerializer.Meta.fields,
            "subtitle",
            "description",
            "isbn13",
            "threads_count",
            "shelf_count",
            "rating_distribution",
            "my_shelf",
        ]
        read_only_fields = fields


# ---------------------------------------------------------------------------
# query parameters / input
# ---------------------------------------------------------------------------
class BookListQuerySerializer(serializers.Serializer):
    """``GET /books/`` query parameters."""

    search = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        help_text="제목·저자·출판사 부분 일치. 공백으로 나눈 단어를 모두 포함하는 책(최대 5단어).",
    )
    category = IdField(
        required=False,
        help_text="카테고리 id",
        error_messages={
            "invalid": "카테고리는 숫자 id여야 합니다.",
            "min_value": "존재하지 않는 카테고리입니다.",
            "max_value": "존재하지 않는 카테고리입니다.",
        },
    )
    ordering = serializers.ChoiceField(
        choices=list(BOOK_ORDERINGS),
        required=False,
        allow_blank=True,
        help_text=f"정렬 (기본 {DEFAULT_BOOK_ORDERING})",
        error_messages={"invalid_choice": "지원하지 않는 정렬입니다: {input}"},
    )

    def validate_category(self, value):
        category = Category.objects.filter(pk=value).first()
        if category is None:
            raise serializers.ValidationError("존재하지 않는 카테고리입니다.")
        return category

    def validate_ordering(self, value):
        return value or DEFAULT_BOOK_ORDERING


class ShelfStatusQuerySerializer(serializers.Serializer):
    """``?status=`` filter for shelf lists (blank = every status)."""

    status = serializers.ChoiceField(
        choices=ShelfEntry.Status.choices,
        required=False,
        allow_blank=True,
        help_text="서재 상태 필터",
        error_messages={"invalid_choice": "올바른 서재 상태가 아닙니다: {input}"},
    )


class ShelfUpsertSerializer(serializers.Serializer):
    """``PUT /books/{id}/shelf/`` body. Business rules live in ``books.services``.

    Omitted optional fields keep their stored value; ``null`` clears them.
    """

    status = serializers.ChoiceField(
        choices=ShelfEntry.Status.choices,
        error_messages={"invalid_choice": "올바른 서재 상태가 아닙니다: {input}"},
    )
    rating = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
        max_value=5,
        error_messages={
            "min_value": "별점은 1점에서 5점 사이여야 합니다.",
            "max_value": "별점은 1점에서 5점 사이여야 합니다.",
        },
    )
    started_at = serializers.DateField(required=False, allow_null=True)
    finished_at = serializers.DateField(required=False, allow_null=True)
