from django.urls import path
from . import views

app_name = 'accounts'
urlpatterns = [
    path('<int:user_pk>/follow/', views.follow_toggle),
    path('update/', views.account_management), # PUT for update, DELETE for delete
]
