"""Thread and comment routes (spec §4.5). Mounted at /api/v1/threads/ and /api/v1/comments/."""

# /api/v1/threads/...  (wave 2)
threads_urlpatterns = []

# /api/v1/comments/<id>/  (wave 2)
comments_urlpatterns = []

# /api/v1/users/<username>/threads/  (wave 2) — mounted under users/ by config.urls
user_threads_urlpatterns = []
