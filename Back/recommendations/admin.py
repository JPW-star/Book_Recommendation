from django.contrib import admin

from .models import RecommendationFeedback, RecommendationLog


@admin.register(RecommendationLog)
class RecommendationLogAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "source", "latency_ms", "prompt_version", "created_at")
    list_select_related = ("user",)
    list_filter = ("source", "prompt_version")
    search_fields = ("user__username", "expanded_query")
    raw_id_fields = ("user",)
    date_hierarchy = "created_at"


@admin.register(RecommendationFeedback)
class RecommendationFeedbackAdmin(admin.ModelAdmin):
    list_display = ("id", "log_id", "user", "book", "value", "created_at")
    list_select_related = ("user", "book")
    list_filter = ("value",)
    search_fields = ("user__username", "book__title")
    raw_id_fields = ("log", "user", "book")
