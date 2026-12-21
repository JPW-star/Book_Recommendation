"""Moderation routes (spec §4.7). Mounted at /api/v1/reports/ and /api/v1/moderation/."""

from django.urls import path

from . import views

# /api/v1/reports/
reports_urlpatterns = [
    path("", views.ReportCreateView.as_view(), name="reports-create"),
]

# /api/v1/moderation/...  (staff only)
moderation_urlpatterns = [
    path("reports/", views.ReportListView.as_view(), name="moderation-reports"),
    path(
        "reports/<int:pk>/resolve/",
        views.ReportResolveView.as_view(),
        name="moderation-report-resolve",
    ),
    path(
        "thread/<int:pk>/unhide/",
        views.ThreadUnhideView.as_view(),
        name="moderation-thread-unhide",
    ),
    path(
        "comment/<int:pk>/unhide/",
        views.CommentUnhideView.as_view(),
        name="moderation-comment-unhide",
    ),
]
