"""AI recommendation routes (spec §4.8). Mounted at /api/v1/recommendations/."""

from django.urls import path

from . import views

recommendations_urlpatterns = [
    path("", views.RecommendView.as_view(), name="recommendations-create"),
    path("options/", views.RecommendationOptionsView.as_view(), name="recommendations-options"),
    path("history/", views.RecommendationHistoryView.as_view(), name="recommendations-history"),
    path("for-you/", views.ForYouView.as_view(), name="recommendations-for-you"),
    path("health/", views.RecommendationHealthView.as_view(), name="recommendations-health"),
    path(
        "<int:pk>/feedback/",
        views.RecommendationFeedbackView.as_view(),
        name="recommendations-feedback",
    ),
]

# /api/v1/books/<id>/similar/ — mounted under books/ by config.urls
book_similar_urlpatterns = [
    path("<int:pk>/similar/", views.SimilarBooksView.as_view(), name="books-similar"),
]
