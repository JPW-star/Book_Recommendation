"""Thread and comment routes (spec §4.5). Mounted at /api/v1/threads/ and /api/v1/comments/."""

from django.urls import path

from . import views

# /api/v1/threads/...
threads_urlpatterns = [
    path("", views.ThreadListCreateView.as_view(), name="threads-list"),
    path("top/", views.ThreadTopView.as_view(), name="threads-top"),
    path("<int:pk>/", views.ThreadDetailView.as_view(), name="threads-detail"),
    path("<int:pk>/like/", views.ThreadLikeView.as_view(), name="threads-like"),
    path(
        "<int:pk>/comments/",
        views.ThreadCommentListCreateView.as_view(),
        name="threads-comments",
    ),
]

# /api/v1/comments/<id>/
comments_urlpatterns = [
    path("<int:pk>/", views.CommentDetailView.as_view(), name="comments-detail"),
]

# /api/v1/users/<username>/threads/ — mounted under users/ by config.urls
user_threads_urlpatterns = [
    path("<str:username>/threads/", views.UserThreadListView.as_view(), name="users-threads"),
]
