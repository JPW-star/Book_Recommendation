"""Admin for threads/comments/likes.

Writes that affect reputation go through ``threads.services`` (delete hooks run before the
rows cascade away), so the admin cannot create content, reassign it, or delete it without
revoking its points. Hiding is moderation's job (report queue / unhide API), so ``is_hidden``
is read-only here.
"""

from django.contrib import admin
from django.db import transaction

from . import services
from .models import Comment, Thread, ThreadLike


class _ServiceDeleteAdmin(admin.ModelAdmin):
    """No "add" in the admin; single and bulk deletes call ``delete_one`` per object."""

    def has_add_permission(self, request):
        return False

    def delete_one(self, obj) -> None:
        raise NotImplementedError

    def delete_model(self, request, obj):
        self.delete_one(obj)

    def delete_queryset(self, request, queryset):
        with transaction.atomic():
            for obj in queryset.select_related(*self.list_select_related).order_by("pk"):
                self.delete_one(obj)


@admin.register(Thread)
class ThreadAdmin(_ServiceDeleteAdmin):
    list_display = ("id", "title", "user", "book", "is_hidden", "created_at")
    list_select_related = ("user", "book")
    list_filter = ("is_hidden",)
    search_fields = ("title", "content", "user__username", "book__title")
    readonly_fields = ("user", "book", "is_hidden", "created_at", "updated_at")
    date_hierarchy = "created_at"

    def delete_one(self, obj) -> None:
        services.delete_thread(obj)


@admin.register(ThreadLike)
class ThreadLikeAdmin(_ServiceDeleteAdmin):
    list_display = ("id", "user", "thread", "created_at")
    list_select_related = ("user", "thread")
    search_fields = ("user__username", "thread__title")

    def has_change_permission(self, request, obj=None):
        return False

    def delete_one(self, obj) -> None:
        services.unlike_thread(obj.thread, obj.user)


@admin.register(Comment)
class CommentAdmin(_ServiceDeleteAdmin):
    list_display = ("id", "__str__", "user", "thread_id", "is_hidden", "created_at")
    list_select_related = ("user",)
    list_filter = ("is_hidden",)
    search_fields = ("content", "user__username")
    readonly_fields = ("user", "thread", "is_hidden", "created_at", "updated_at")
    date_hierarchy = "created_at"

    def delete_one(self, obj) -> None:
        services.delete_comment(obj)
