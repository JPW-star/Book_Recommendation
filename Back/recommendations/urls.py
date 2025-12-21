from django.urls import path
from . import views

app_name = 'recommendations'
urlpatterns = [
    path('', views.recommend_books, name='recommend_books'),
]
