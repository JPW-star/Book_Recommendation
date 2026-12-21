"""Account routes. Mounted at /api/v1/auth/ and /api/v1/users/ (spec §4.2, §4.3)."""

from django.urls import path

from . import views

auth_urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="auth-register"),
    path("login/", views.LoginView.as_view(), name="auth-login"),
    path("token/refresh/", views.TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("google/", views.GoogleLoginView.as_view(), name="auth-google"),
    path("password/change/", views.PasswordChangeView.as_view(), name="auth-password-change"),
]

# Fixed paths (me/, ranking/) must stay above "<str:username>/..." routes.
# wave 2: ranking/, <username>/, <username>/follow/, followers/, followings/, threads/,
#         shelf/, stats/
users_urlpatterns = [
    path("me/", views.MeView.as_view(), name="users-me"),
]
