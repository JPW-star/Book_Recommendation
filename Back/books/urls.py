"""Book and shelf routes (spec §4.4). Mounted at /api/v1/books/ and /api/v1/shelf/."""

# /api/v1/books/...  (wave 2: list, autocomplete, categories, top, featured, detail,
#                     similar, PUT/DELETE <id>/shelf/)
books_urlpatterns = []

# /api/v1/shelf/  (wave 2: my shelf list)
shelf_urlpatterns = []

# /api/v1/users/<username>/shelf/  (wave 2: public shelf list) — mounted under users/ by config.urls
user_shelf_urlpatterns = []
