from django.contrib import admin

from .models import Comment, Thread, ThreadLike


@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "user", "book", "is_hidden", "created_at")
    list_select_related = ("user", "book")
    list_filter = ("is_hidden",)
    list_editable = ("is_hidden",)
    search_fields = ("title", "content", "user__username", "book__title")
    raw_id_fields = ("user", "book")
    date_hierarchy = "created_at"


@admin.register(ThreadLike)
class ThreadLikeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "thread", "created_at")
    list_select_related = ("user", "thread")
    search_fields = ("user__username", "thread__title")
    raw_id_fields = ("user", "thread")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "__str__", "user", "thread_id", "is_hidden", "created_at")
    list_select_related = ("user",)
    list_filter = ("is_hidden",)
    search_fields = ("content", "user__username")
    raw_id_fields = ("user", "thread")
    date_hierarchy = "created_at"
