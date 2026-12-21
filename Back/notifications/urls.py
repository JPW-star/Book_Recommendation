"""Notification routes (spec §4.6). Mounted at /api/v1/notifications/."""

from django.urls import path

from . import views

notifications_urlpatterns = [
    path("", views.NotificationListView.as_view(), name="notifications-list"),
    path("unread-count/", views.UnreadCountView.as_view(), name="notifications-unread-count"),
    path("read-all/", views.NotificationReadAllView.as_view(), name="notifications-read-all"),
    path("<int:pk>/read/", views.NotificationReadView.as_view(), name="notifications-read"),
]
