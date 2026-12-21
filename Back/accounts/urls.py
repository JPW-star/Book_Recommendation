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
    path("config/", views.AuthConfigView.as_view(), name="auth-config"),
]

# Fixed paths (me/, ranking/) must stay above the "<str:username>/..." routes.
# <username>/threads/ and <username>/shelf/ are mounted by config.urls from threads/books.
users_urlpatterns = [
    path("me/", views.MeView.as_view(), name="users-me"),
    path("ranking/", views.RankingView.as_view(), name="users-ranking"),
    path("<str:username>/", views.UserProfileView.as_view(), name="users-detail"),
    path("<str:username>/follow/", views.FollowView.as_view(), name="users-follow"),
    path("<str:username>/followers/", views.FollowersView.as_view(), name="users-followers"),
    path("<str:username>/followings/", views.FollowingsView.as_view(), name="users-followings"),
    path("<str:username>/stats/", views.UserStatsView.as_view(), name="users-stats"),
]
