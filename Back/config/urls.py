"""Root URLConf. All API endpoints live under ``/api/v1/`` (spec §4)."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from accounts.urls import auth_urlpatterns, users_urlpatterns
from books.urls import books_urlpatterns, shelf_urlpatterns, user_shelf_urlpatterns
from moderation.urls import moderation_urlpatterns, reports_urlpatterns
from notifications.urls import notifications_urlpatterns
from recommendations.urls import book_similar_urlpatterns, recommendations_urlpatterns
from threads.urls import (
    comments_urlpatterns,
    threads_urlpatterns,
    user_threads_urlpatterns,
)

api_v1_patterns = [
    path("auth/", include(auth_urlpatterns)),
    path("users/", include(users_urlpatterns)),
    # Owned by other apps but nested under the same prefixes (see each app's urls.py).
    path("users/", include(user_threads_urlpatterns)),
    path("users/", include(user_shelf_urlpatterns)),
    path("books/", include(books_urlpatterns)),
    path("books/", include(book_similar_urlpatterns)),
    path("shelf/", include(shelf_urlpatterns)),
    path("threads/", include(threads_urlpatterns)),
    path("comments/", include(comments_urlpatterns)),
    path("notifications/", include(notifications_urlpatterns)),
    path("reports/", include(reports_urlpatterns)),
    path("moderation/", include(moderation_urlpatterns)),
    path("recommendations/", include(recommendations_urlpatterns)),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_v1_patterns)),
]

if settings.API_DOCS_ENABLED:
    from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path(
            "api/schema/swagger-ui/",
            SpectacularSwaggerView.as_view(url_name="schema"),
            name="swagger-ui",
        ),
    ]
