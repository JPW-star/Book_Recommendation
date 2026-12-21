"""Book and shelf routes (spec §4.4). Mounted at /api/v1/books/ and /api/v1/shelf/."""

from django.urls import path

from . import views

# /api/v1/books/...  (<id>/similar/ is recommendations.urls.book_similar_urlpatterns)
books_urlpatterns = [
    path("", views.BookListView.as_view(), name="books-list"),
    path("autocomplete/", views.BookAutocompleteView.as_view(), name="books-autocomplete"),
    path("categories/", views.CategoryListView.as_view(), name="books-categories"),
    path("top/", views.TopBooksView.as_view(), name="books-top"),
    path("featured/", views.FeaturedBooksView.as_view(), name="books-featured"),
    path("<int:pk>/", views.BookDetailView.as_view(), name="books-detail"),
    path("<int:pk>/shelf/", views.BookShelfView.as_view(), name="books-shelf"),
]

# /api/v1/shelf/
shelf_urlpatterns = [
    path("", views.MyShelfView.as_view(), name="shelf-list"),
]

# /api/v1/users/<username>/shelf/ — mounted under users/ by config.urls
user_shelf_urlpatterns = [
    path("<str:username>/shelf/", views.UserShelfView.as_view(), name="users-shelf"),
]
