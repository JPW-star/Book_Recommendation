from django.urls import path
from . import views

app_name = 'threads'
urlpatterns = [
    path('', views.thread_list_create, name='thread_list_create'),
    path('my/', views.my_threads, name='my_threads'),
    path('top/', views.top_threads, name='top_threads'),
    path('<int:thread_pk>/', views.thread_detail, name='thread_detail'),
    path('<int:thread_pk>/likes/', views.thread_likes, name='thread_likes'),
    path('<int:thread_pk>/comments/', views.comment_list_create, name='comment_list_create'),
    path('comments/<int:comment_pk>/', views.comment_delete, name='comment_delete'),
    path('following/', views.following_threads, name='following_threads'),
]
