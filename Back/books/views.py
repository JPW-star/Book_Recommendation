from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Book, Category
from .serializers import BookListSerializer, BookDetailSerializer, CategorySerializer

@api_view(['GET'])
@permission_classes([AllowAny])
def book_list(request):
    category_name = request.query_params.get('category')
    if category_name:
        books = Book.objects.filter(category__name=category_name)
    else:
        books = Book.objects.all()
    serializer = BookListSerializer(books, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def book_detail(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    serializer = BookDetailSerializer(book, context={'request': request})
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def book_likes(request, book_pk):
    book = get_object_or_404(Book, pk=book_pk)
    if book.like_users.filter(pk=request.user.pk).exists():
        book.like_users.remove(request.user)
        liked = False
    else:
        book.like_users.add(request.user)
        liked = True
    return Response({'liked': liked, 'count': book.like_users.count()})

@api_view(['GET'])
@permission_classes([AllowAny])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def top_books(request):
    books = Book.objects.all().order_by('-customerReviewRank')[100:110]
    serializer = BookListSerializer(books, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def featured_books(request):
    # ------------------------------------------------------------------
    # [설정] 메인 페이지 헤더(Hero)에 노출시킬 추천 도서의 ID를 아래 리스트에 넣어주세요.
    # ------------------------------------------------------------------
    curated_ids = [99, 3892, 777]

    # 지정된 ID의 책들을 가져옵니다.
    books = Book.objects.filter(pk__in=curated_ids)
    
    # 3. 책 정보를 시리얼라이징해서 반환
    serializer = BookListSerializer(books, many=True, context={'request': request})
    return Response(serializer.data)
