"""Book-side output shapes (spec §4.1).

Shared contract (imported by threads, recommendations, accounts): ``CategoryOutSerializer``,
``BookMiniSerializer`` and ``BookListSerializer``. ``BookListSerializer`` expects a queryset
from ``books.selectors.with_book_stats`` (falls back to 0/None if not annotated).
Wave 2 adds BookDetail/Shelf serializers here.
"""

from rest_framework import serializers

from .models import Book, Category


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
        value = getattr(obj, "rating_avg", None)
        return round(value, 1) if value is not None else None

    def get_rating_count(self, obj) -> int:
        return getattr(obj, "rating_count", 0) or 0
