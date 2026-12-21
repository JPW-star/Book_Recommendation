"""Notification center endpoints (spec §4.6). Everything is scoped to ``request.user``."""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.utils import parse_bool

from .models import Notification
from .selectors import notifications_for, unread_count
from .serializers import NotificationSerializer, UnreadCountSerializer
from .services import mark_all_read, mark_read


@extend_schema(
    parameters=[
        OpenApiParameter(
            "unread", OpenApiTypes.BOOL, description="true면 읽지 않은 알림만 (기본 false)"
        )
    ]
)
class NotificationListView(generics.ListAPIView):
    """GET /notifications/?unread=true — newest first."""

    permission_classes = [IsAuthenticated]
    serializer_class = NotificationSerializer
    queryset = Notification.objects.none()  # schema only; see get_queryset

    def get_queryset(self):
        unread_only = parse_bool(self.request.query_params.get("unread"))
        return notifications_for(self.request.user, unread_only=unread_only)


class UnreadCountView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=UnreadCountSerializer)
    def get(self, request):
        return Response({"count": unread_count(request.user)})


class NotificationReadView(APIView):
    """POST /notifications/<id>/read/ — 404 for ids that are not the caller's."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=None,
        responses={204: None, 404: OpenApiResponse(description="not_found")},
    )
    def post(self, request, pk: int):
        mark_read(request.user, pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


class NotificationReadAllView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=None, responses={204: None})
    def post(self, request):
        mark_all_read(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
