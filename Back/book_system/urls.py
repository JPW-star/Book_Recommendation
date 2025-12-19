from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/accounts/', include('accounts.urls')),
    path('api/v1/books/', include('books.urls')),
    path('api/v1/recommendations/', include('recommendations.urls')),
    path('api/v1/threads/', include('threads.urls')),
    path('dj-rest-auth/', include('dj_rest_auth.urls')),
    path('dj-rest-auth/registration/', include('dj_rest_auth.registration.urls')),
    # OpenAPI 스키마 경로
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # Swagger UI: 대화형 API 문서
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    # Redoc: 가독성이 좋은 문서
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]
