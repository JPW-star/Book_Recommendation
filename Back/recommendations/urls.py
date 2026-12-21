"""AI recommendation routes (spec §4.8). Mounted at /api/v1/recommendations/."""

# wave 2: options, POST, history, <id>/feedback/, for-you, health
recommendations_urlpatterns = []

# /api/v1/books/<id>/similar/  (wave 2) — mounted under books/ by config.urls
book_similar_urlpatterns = []
