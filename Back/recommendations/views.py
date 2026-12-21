"""AI recommendation endpoints (spec §4.8) and ``GET /books/{id}/similar/``.

Views only validate, call a service and serialize; the pipeline lives in ``services``.
"""

import logging

from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.utils.cache import patch_cache_control
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.settings import api_settings
from rest_framework.views import APIView

from books.models import Book, Category
from books.serializers import BookListSerializer, CategoryOutSerializer
from core.permissions import IsStaff
from core.throttles import AIRateThrottle

from . import conf
from .errors import AIError
from .retrieval.vector_store import get_vector_store
from .serializers import (
    FeedbackRequestSerializer,
    OptionOutSerializer,
    RecItemSerializer,
    RecommendationHealthSerializer,
    RecommendationHistorySerializer,
    RecommendationOptionsSerializer,
    RecommendationOutSerializer,
    RecommendRequestSerializer,
)
from .services.for_you import for_you
from .services.history import build_history, history_queryset, submit_feedback
from .services.items import load_books_in_order, rec_items
from .services.recommend import recommend
from .services.similar import similar_book_ids

logger = logging.getLogger(__name__)

_VALIDATION = OpenApiResponse(description="validation_error")
_NOT_FOUND = OpenApiResponse(description="not_found")


def _options(options) -> list[dict]:
    return OptionOutSerializer(
        [{"value": option.value, "label": option.label} for option in options], many=True
    ).data


@extend_schema(
    tags=["recommendations"],
    summary="AI 추천 선택지",
    responses={200: RecommendationOptionsSerializer},
)
class RecommendationOptionsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        categories = Category.objects.annotate(book_count=Count("books")).order_by("order", "id")
        return Response(
            {
                "categories": CategoryOutSerializer(categories, many=True).data,
                "moods": _options(conf.MOODS),
                "difficulties": _options(conf.DIFFICULTIES),
            }
        )


class RecommendView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [*api_settings.DEFAULT_THROTTLE_CLASSES, AIRateThrottle]

    @extend_schema(
        tags=["recommendations"],
        summary="AI 도서 추천 (3권)",
        description=(
            "AI가 실패하면(키 없음, 벡터 DB 없음, 시간 초과, 응답 오류) 인기 도서로 채우고 "
            "source를 FALLBACK으로 돌려준다. fallback_reason: AI면 null, not_configured(다시 "
            "시도해도 소용없음), unavailable(다시 시도하면 될 수 있음), no_candidates(제외 후 "
            "후보 없음), partial(AI가 1~2권만 골라 나머지를 인기 도서로 채움). throttle scope `ai`."
        ),
        request=RecommendRequestSerializer,
        responses={200: RecommendationOutSerializer, 400: _VALIDATION},
    )
    def post(self, request):
        serializer = RecommendRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = recommend(request.user, serializer.to_params())
        data = {
            "id": result.log.pk,
            "source": result.log.source,
            "fallback_reason": result.fallback_reason,
            "items": result.items,
        }
        return Response(RecommendationOutSerializer(data, context={"request": request}).data)


@extend_schema(
    tags=["recommendations"],
    summary="내 추천 기록",
    responses={200: RecommendationHistorySerializer(many=True)},
)
class RecommendationHistoryView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RecommendationHistorySerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return history_queryset(None).none()
        return history_queryset(self.request.user)

    def list(self, request, *args, **kwargs):
        page = self.paginate_queryset(self.get_queryset())
        entries = build_history(page, request.user)
        serializer = self.get_serializer(entries, many=True)
        return self.get_paginated_response(serializer.data)


class RecommendationFeedbackView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["recommendations"],
        summary="추천 피드백 (upsert)",
        request=FeedbackRequestSerializer,
        responses={204: None, 400: _VALIDATION, 404: _NOT_FOUND},
    )
    def post(self, request, pk: int):
        serializer = FeedbackRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        submit_feedback(
            request.user,
            log_id=pk,
            book_id=serializer.validated_data["book_id"],
            value=serializer.validated_data["value"],
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    tags=["recommendations"],
    summary="나를 위한 추천 (최대 12권, LLM 미사용)",
    responses={200: RecItemSerializer(many=True)},
)
class ForYouView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = rec_items(for_you(request.user))
        return Response(RecItemSerializer(items, many=True, context={"request": request}).data)


@extend_schema(
    tags=["recommendations"],
    summary="AI 추천 상태 (관리자)",
    responses={200: RecommendationHealthSerializer},
)
class RecommendationHealthView(APIView):
    permission_classes = [IsStaff]

    def get(self, request):
        store = get_vector_store()
        vector_count, collection_model = 0, None
        try:
            info = store.info()
            vector_count, collection_model = info.count, info.embedding_model
        except AIError as exc:
            logger.warning("vector store unavailable for health check: %s", exc.reason)
        configured = conf.embedding_model()
        data = {
            "vector_count": vector_count,
            "book_count": Book.objects.count(),
            "embedding_model": collection_model,
            "api_configured": conf.api_configured(),
            "collection": store.name,
            "configured_embedding_model": configured,
            "chat_model": conf.chat_model(),
            "model_mismatch": bool(collection_model) and collection_model != configured,
        }
        return Response(RecommendationHealthSerializer(data).data)


@extend_schema(
    tags=["books"],
    summary="비슷한 책 (최대 8권)",
    responses={200: BookListSerializer(many=True), 404: _NOT_FOUND},
)
class SimilarBooksView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk: int):
        book = get_object_or_404(Book.objects.only("id", "title", "category_id"), pk=pk)
        books = load_books_in_order(similar_book_ids(book))
        response = Response(BookListSerializer(books, many=True, context={"request": request}).data)
        patch_cache_control(response, public=True, max_age=conf.SIMILAR_HTTP_MAX_AGE)
        return response
