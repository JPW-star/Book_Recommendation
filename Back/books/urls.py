from django.urls import path
from . import views

app_name = 'books'
urlpatterns = [
    path('', views.book_list),
    path('categories/', views.category_list),
    path('<int:book_pk>/', views.book_detail),
    path('<int:book_pk>/likes/', views.book_likes),
]
