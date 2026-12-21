from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "target_type",
        "thread_id",
        "comment_id",
        "reason",
        "status",
        "reporter",
        "resolved_by",
        "created_at",
    )
    list_select_related = ("reporter", "resolved_by")
    list_filter = ("status", "reason")
    search_fields = ("reporter__username", "detail")
    raw_id_fields = ("reporter", "thread", "comment", "resolved_by")
    date_hierarchy = "created_at"
