from django.urls import path
from . import views

app_name = 'accounts'
urlpatterns = [
    path('profile/<str:username>/', views.profile, name='profile'),
    path('<int:user_pk>/follow/', views.follow_toggle, name='follow_toggle'),
    path('update/', views.account_management, name='account_management'),
    path('google/login/', views.GoogleLogin.as_view(), name='google_login'),
]
