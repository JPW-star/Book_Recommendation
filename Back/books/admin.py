from django.contrib import admin
from django.db.models import Count

from .models import Book, Category, ShelfEntry


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug", "order", "book_count")
    list_editable = ("order",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_book_count=Count("books"))

    @admin.display(description="도서 수", ordering="_book_count")
    def book_count(self, obj):
        return obj._book_count


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "author",
        "publisher",
        "category",
        "customer_review_rank",
        "pubdate",
        "is_featured",
    )
    list_select_related = ("category",)
    list_filter = ("is_featured", "category")
    list_editable = ("is_featured",)
    search_fields = ("title", "author", "publisher", "isbn13")
    date_hierarchy = "pubdate"
    list_per_page = 50


@admin.register(ShelfEntry)
class ShelfEntryAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "book", "status", "rating", "finished_at", "updated_at")
    list_select_related = ("user", "book")
    list_filter = ("status", "rating")
    search_fields = ("user__username", "book__title")
    raw_id_fields = ("user", "book")
