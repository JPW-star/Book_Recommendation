from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Follow, User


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


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("id", "follower", "following", "created_at")
    list_select_related = ("follower", "following")
    search_fields = ("follower__username", "following__username")
    raw_id_fields = ("follower", "following")
    date_hierarchy = "created_at"
