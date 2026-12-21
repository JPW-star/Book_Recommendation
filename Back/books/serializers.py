"""Book-side output shapes (spec §4.1). Wave 2 adds BookMini/BookList/BookDetail/Shelf."""

from rest_framework import serializers

from .models import Category


class CategoryOutSerializer(serializers.ModelSerializer):
    """``CategoryOut {id, name, slug, book_count}``; ``book_count`` must be annotated."""

    book_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "book_count"]
        read_only_fields = fields
