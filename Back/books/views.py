from django.shortcuts import render
from django.shortcuts import get_list_or_404, get_object_or_404
from django.db.models import Count

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Category, Book, Thread, Comment
from .serializers import (
    CategoryListSerializer,
    BookListSerializer,
    BookSerializer,
    ThreadListSerializer,
    ThreadSerializer,
    ThreadCreateSerializer,
    CommentCreateSerializer,
    CommentSerializer,
)

# Create your views here.


@api_view(["GET"])
def category_list(request):
    # 모든 카테고리를 가져와 응답
    categories = get_list_or_404(Category)
    serializer = CategoryListSerializer(categories, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
def book_list(request):
    # 모든 도서를 가져와 간단한 리스트로 응답
    books = get_list_or_404(Book)
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
def book_detail(request, book_pk):
    # 단일 도서 상세: 연결된 threads 개수를 annotate로 포함시켜 반환
    book = Book.objects.annotate(num_of_threads=Count("threads")).get(pk=book_pk)
    serializer = BookSerializer(book)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
def thread_list(request):
    # 모든 쓰레드를 목록으로 반환
    threads = get_list_or_404(Thread)
    serializer = ThreadListSerializer(threads, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET", "PUT", "DELETE"])
def thread_detail(request, thread_pk):

    if request.method == "GET":
        # 단일 쓰레드 상세: 연결된 댓글 수를 annotate로 포함
        thread = Thread.objects.annotate(num_of_comments=Count("comments")).get(
            pk=thread_pk
        )
        serializer = ThreadSerializer(thread)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == "PUT":
        # 쓰레드 수정: 존재 확인 후 전달된 데이터로 업데이트
        thread = get_object_or_404(Thread, pk=thread_pk)
        serializer = ThreadSerializer(thread, data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            # 업데이트 후 다시 annotate 해서 최신의 num_of_comments 포함하여 반환
            thread = Thread.objects.annotate(num_of_comments=Count("comments")).get(
                pk=thread_pk
            )
            serializer = ThreadSerializer(thread)
            return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == "DELETE":
        # 쓰레드 삭제
        thread = get_object_or_404(Thread, pk=thread_pk)
        thread.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
def create_thread(request, book_pk):
    # 특정 도서에 새로운 쓰레드를 생성
    # URL에서 book_pk를 받아서 Book 객체를 조회 후, 생성용 serializer로 검증하여 저장
    book = get_object_or_404(Book, pk=book_pk)
    serializer = ThreadCreateSerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        serializer.save(book=book)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
def create_comment(request, thread_pk):
    # 특정 쓰레드에 댓글 생성
    thread = get_object_or_404(Thread, pk=thread_pk)
    serializer = CommentCreateSerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        serializer.save(thread=thread)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET", "PUT", "DELETE"])
def comment_detail(request, comment_pk):
    
    if request.method == "GET":
        # 단일 댓글 상세 조회
        comment = get_object_or_404(Comment, pk=comment_pk)
        serializer = CommentSerializer(comment)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    elif request.method == "PUT":
        # 댓글 수정
        comment = get_object_or_404(Comment, pk=comment_pk)
        serializer = CommentSerializer(comment, data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
    elif request.method == "DELETE":
        # 댓글 삭제
        comment = get_object_or_404(Comment, pk=comment_pk)
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)