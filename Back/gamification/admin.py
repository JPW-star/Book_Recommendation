from django.contrib import admin
from django.db import transaction

from . import services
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
    """The ledger mirrors ``User.reputation``: rows cannot be added or edited here, and deleting
    one goes through ``services.revoke`` so its points are taken back too. (Delete permission
    stays on so that deleting a user, whose events cascade, is not blocked.)"""

    list_display = ("id", "user", "kind", "object_id", "points", "created_at")
    list_select_related = ("user",)
    list_filter = ("kind",)
    search_fields = ("user__username",)
    raw_id_fields = ("user",)
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def delete_model(self, request, obj):
        services.revoke(obj.user, obj.kind, obj.object_id)

    def delete_queryset(self, request, queryset):
        with transaction.atomic():
            for event in queryset.select_related("user").order_by("pk"):
                services.revoke(event.user, event.kind, event.object_id)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "date")
    list_select_related = ("user",)
    search_fields = ("user__username",)
    raw_id_fields = ("user",)
    date_hierarchy = "date"
