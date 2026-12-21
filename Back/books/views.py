"""Book and shelf endpoints (spec §4.4).

``/books/{id}/similar/`` lives in ``recommendations`` (``book_similar_urlpatterns``).
"""

import logging

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.selectors import get_active_user_or_404

from . import selectors, services
from .models import Book, ShelfEntry
from .serializers import (
    BookDetailSerializer,
    BookListQuerySerializer,
    BookListSerializer,
    BookMiniSerializer,
    CategoryOutSerializer,
    ShelfEntrySerializer,
    ShelfOutSerializer,
    ShelfStatusQuerySerializer,
    ShelfUpsertSerializer,
)

logger = logging.getLogger(__name__)

_NOT_FOUND = OpenApiResponse(description="not_found")
_VALIDATION = OpenApiResponse(description="validation_error")


def _query_params(serializer_class, request) -> dict:
    serializer = serializer_class(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


# ---------------------------------------------------------------------------
# books
# ---------------------------------------------------------------------------
@extend_schema(
    tags=["books"],
    summary="도서 목록",
    parameters=[BookListQuerySerializer],
    responses={200: BookListSerializer(many=True), 400: _VALIDATION},
)
class BookListView(generics.ListAPIView):
    """Search / filter / order books. Paginated."""

    serializer_class = BookListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Book.objects.none()
        params = _query_params(BookListQuerySerializer, self.request)
        return selectors.book_list(
            search=params.get("search"),
            category=params.get("category"),
            ordering=params.get("ordering"),
        )


@extend_schema(
    tags=["books"],
    summary="도서 자동완성",
    parameters=[
        OpenApiParameter("q", str, description="검색어 (2자 미만이면 빈 배열)", required=False),
    ],
    responses={200: BookMiniSerializer(many=True)},
)
class BookAutocompleteView(APIView):
    """Up to 8 ``BookMini``; prefix matches first."""

    permission_classes = [AllowAny]

    def get(self, request):
        books = selectors.autocomplete(request.query_params.get("q"))
        return Response(BookMiniSerializer(books, many=True).data)


@extend_schema(tags=["books"], summary="카테고리 목록")
class CategoryListView(generics.ListAPIView):
    """Every category with ``book_count``, in display order (not paginated)."""

    serializer_class = CategoryOutSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return selectors.categories_with_counts()


@extend_schema(tags=["books"], summary="인기 도서 10권")
class TopBooksView(generics.ListAPIView):
    """Top 10 by popularity, then Aladin rank, then publication date (not paginated)."""

    serializer_class = BookListSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return selectors.top_books(10)


@extend_schema(tags=["books"], summary="메인 추천 도서 3권")
class FeaturedBooksView(generics.ListAPIView):
    """``is_featured`` books (max 3), topped up with the most popular books."""

    serializer_class = BookListSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        return selectors.featured_books(3)


class BookDetailView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["books"],
        summary="도서 상세",
        description="`my_shelf`는 로그인한 사용자의 서재 항목(없으면 null)이다.",
        responses={200: BookDetailSerializer, 404: _NOT_FOUND},
    )
    def get(self, request, pk: int):
        try:
            book = selectors.book_detail(pk, user=request.user)
        except Book.DoesNotExist as exc:
            raise NotFound("도서를 찾을 수 없습니다.") from exc
        return Response(BookDetailSerializer(book).data)


# ---------------------------------------------------------------------------
# shelf
# ---------------------------------------------------------------------------
class BookShelfView(APIView):
    """Upsert / remove the current user's shelf entry for one book."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["shelf"],
        summary="서재에 담기·수정 (upsert)",
        description=(
            "보내지 않은 필드는 저장된 값을 유지하고 null은 값을 지운다. "
            "READ인데 finished_at이 없으면 오늘 날짜, WISH로 바꾸면 finished_at을 지운다. "
            "새로 담으면 201, 수정이면 200."
        ),
        request=ShelfUpsertSerializer,
        responses={
            200: ShelfOutSerializer,
            201: ShelfOutSerializer,
            400: _VALIDATION,
            404: _NOT_FOUND,
        },
    )
    def put(self, request, pk: int):
        book = get_object_or_404(Book, pk=pk)
        serializer = ShelfUpsertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        entry, created = services.upsert_shelf_entry(
            request.user, book, **serializer.validated_data
        )
        return Response(
            ShelfOutSerializer(entry).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["shelf"],
        summary="서재에서 빼기",
        request=None,
        responses={204: None, 404: _NOT_FOUND},
    )
    def delete(self, request, pk: int):
        book = get_object_or_404(Book, pk=pk)
        if not services.remove_shelf_entry(request.user, book):
            raise NotFound("서재에 없는 도서입니다.")
        return Response(status=status.HTTP_204_NO_CONTENT)


class _ShelfListView(generics.ListAPIView):
    serializer_class = ShelfEntrySerializer

    def get_shelf_owner(self):
        raise NotImplementedError

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return ShelfEntry.objects.none()
        params = _query_params(ShelfStatusQuerySerializer, self.request)
        return selectors.shelf_entries(self.get_shelf_owner(), status=params.get("status"))


@extend_schema(
    tags=["shelf"],
    summary="내 서재",
    parameters=[ShelfStatusQuerySerializer],
    responses={200: ShelfEntrySerializer(many=True), 400: _VALIDATION},
)
class MyShelfView(_ShelfListView):
    permission_classes = [IsAuthenticated]

    def get_shelf_owner(self):
        return self.request.user


@extend_schema(
    tags=["shelf"],
    summary="사용자 서재 (공개)",
    parameters=[ShelfStatusQuerySerializer],
    responses={200: ShelfEntrySerializer(many=True), 400: _VALIDATION, 404: _NOT_FOUND},
)
class UserShelfView(_ShelfListView):
    permission_classes = [AllowAny]

    def get_shelf_owner(self):
        return get_active_user_or_404(self.kwargs["username"])
