from django.shortcuts import render
from django.shortcuts import get_list_or_404, get_object_or_404

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Category, Book, Thread
from .serializers import CategoryListSerializer, BookListSerializer, BookSerializer, ThreadListSerializer

# Create your views here.

@api_view(['GET'])
def category_list(request):
    categories = get_list_or_404(Category)
    serializer = CategoryListSerializer(categories, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def book_list(request):
    books = get_list_or_404(Book)
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def book_detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = BookSerializer(book)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def thread_list(request):
    threads = get_list_or_404(Thread)
    serializer = ThreadListSerializer(threads, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)