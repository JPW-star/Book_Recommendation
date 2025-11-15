from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    # 카테고리 목록 조회
    path('categories/', views.category_list),
    # 도서 목록 조회
    path('books/', views.book_list),
    # 단일 도서 상세 조회
    path('books/<int:book_pk>/', views.book_detail),
    # 쓰레드 목록 조회
    path('threads/', views.thread_list),
    # 단일 쓰레드 조회/수정/삭제
    path('threads/<int:thread_pk>/', views.thread_detail),
    # 특정 도서에 쓰레드 생성 (POST)
    path('books/<int:book_pk>/threads/', views.create_thread),
    # 특정 쓰레드에 댓글 생성 (POST)
    path('threads/<int:thread_pk>/comments/', views.create_comment),
    # 단일 댓글 조회/수정/삭제
    path('comments/<int:comment_pk>/', views.comment_detail),
]
