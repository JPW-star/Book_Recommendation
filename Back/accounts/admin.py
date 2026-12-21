from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.db import transaction

from .models import Follow, User
from .services import delete_account


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        "username",
        "email",
        "rank",
        "reputation",
        "attendance_count",
        "has_google",
        "is_staff",
        "is_active",
        "date_joined",
    )
    list_filter = ("rank", "is_staff", "is_active", "is_superuser")
    search_fields = ("username", "email")
    ordering = ("-date_joined",)
    readonly_fields = ("google_sub", "reputation", "rank", "attendance_count", "last_login")
    filter_horizontal = ("favorite_categories", "groups", "user_permissions")
    fieldsets = (
        *BaseUserAdmin.fieldsets,
        (
            "커뮤니티",
            {
                "fields": (
                    "bio",
                    "favorite_categories",
                    "google_sub",
                    "reputation",
                    "rank",
                    "attendance_count",
                )
            },
        ),
    )

    @admin.display(boolean=True, description="구글 연결")
    def has_google(self, obj):
        return bool(obj.google_sub)

    # deleting goes through the account service: other users' points earned through this
    # account's threads/likes are revoked and its refresh tokens blacklisted first
    def delete_model(self, request, obj):
        delete_account(obj)

    def delete_queryset(self, request, queryset):
        with transaction.atomic():
            for user in queryset.order_by("pk"):
                delete_account(user)


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("id", "follower", "following", "created_at")
    list_select_related = ("follower", "following")
    search_fields = ("follower__username", "following__username")
    raw_id_fields = ("follower", "following")
    date_hierarchy = "created_at"
