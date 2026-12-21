from django.contrib import admin

from .models import Attendance, Badge, ReputationEvent, UserBadge


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ("id", "icon", "code", "name", "rule", "threshold")
    list_filter = ("rule",)
    search_fields = ("code", "name")


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "badge", "acquired_at")
    list_select_related = ("user", "badge")
    list_filter = ("badge",)
    search_fields = ("user__username", "badge__code")
    raw_id_fields = ("user",)


@admin.register(ReputationEvent)
class ReputationEventAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "kind", "object_id", "points", "created_at")
    list_select_related = ("user",)
    list_filter = ("kind",)
    search_fields = ("user__username",)
    raw_id_fields = ("user",)
    date_hierarchy = "created_at"


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "date")
    list_select_related = ("user",)
    search_fields = ("user__username",)
    raw_id_fields = ("user",)
    date_hierarchy = "date"
