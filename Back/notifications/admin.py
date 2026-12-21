from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("id", "type", "recipient", "actor", "thread_id", "is_read", "created_at")
    list_select_related = ("recipient", "actor")
    list_filter = ("type", "is_read")
    search_fields = ("recipient__username", "actor__username")
    raw_id_fields = ("recipient", "actor", "thread", "comment")
    date_hierarchy = "created_at"
