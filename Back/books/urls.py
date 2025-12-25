from django.urls import path
from . import views

app_name = 'books'
urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('top/', views.top_books, name='top_books'),
    path('featured/', views.featured_books, name='featured_books'),
    path('categories/', views.category_list, name='category_list'),
    path('<int:book_pk>/', views.book_detail, name='book_detail'),
    path('<int:book_pk>/likes/', views.book_likes, name='book_likes'),
]
