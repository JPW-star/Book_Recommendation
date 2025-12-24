from django.urls import path
from . import views

app_name = 'accounts'
urlpatterns = [
    path('profile/<str:username>/', views.profile, name='profile'),
    path('<int:user_pk>/follow/', views.follow_toggle, name='follow_toggle'),
    path('update/', views.account_management, name='account_management'),
    path('google/login/', views.google_login_code, name='google_login'),
    path('notifications/<int:notification_pk>/read/', views.notification_read, name='notification_read'),
    # path('google/login/old/', views.GoogleLogin.as_view(), name='google_login_old'),
]