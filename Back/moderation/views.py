"""Report (user) and moderation (staff) endpoints (spec §4.7). Logic lives in ``services``."""

from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsStaff

from . import services
from .models import Report
from .selectors import report_queue
from .serializers import (
    ReportCreatedSerializer,
    ReportCreateSerializer,
    ReportOutSerializer,
    ReportQuerySerializer,
    ReportResolveSerializer,
    UnhideOutSerializer,
)


class ReportCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="신고",
        request=ReportCreateSerializer,
        responses={
            201: ReportCreatedSerializer,
            400: OpenApiResponse(description="validation_error / own_content"),
            404: OpenApiResponse(description="대상이 없거나 숨김 처리됨"),
            409: OpenApiResponse(description="conflict: 이미 신고함"),
        },
    )
    def post(self, request):
        serializer = ReportCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = services.create_report(request.user, **serializer.validated_data)
        return Response(ReportCreatedSerializer(report).data, status=status.HTTP_201_CREATED)


class ReportListView(generics.ListAPIView):
    queryset = Report.objects.none()  # schema introspection only; see get_queryset
    serializer_class = ReportOutSerializer
    permission_classes = [IsStaff]

    def get_queryset(self):
        data = {k: v for k, v in self.request.query_params.items() if v.strip() != ""}
        if "status" in data:
            data["status"] = data["status"].upper()
        params = ReportQuerySerializer(data=data)
        params.is_valid(raise_exception=True)
        return report_queue(params.validated_data["status"])

    @extend_schema(summary="신고 목록 (staff)", parameters=[ReportQuerySerializer])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class ReportResolveView(APIView):
    permission_classes = [IsStaff]

    @extend_schema(
        summary="신고 처리 (staff)",
        description=(
            "hide: 대상을 숨기고 같은 대상의 PENDING 신고를 모두 RESOLVED로 바꾸며 작성자에게 "
            "CONTENT_HIDDEN 알림을 보낸다. dismiss: 이 신고만 DISMISSED. "
            "이미 처리된 신고면 409."
        ),
        parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="신고 id")],
        request=ReportResolveSerializer,
        responses={200: ReportOutSerializer, 409: OpenApiResponse(description="conflict")},
    )
    def post(self, request, pk):
        serializer = ReportResolveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = services.resolve_report(pk, request.user, serializer.validated_data["action"])
        report = report_queue(status=None).get(pk=report.pk)
        return Response(ReportOutSerializer(report).data)


class _UnhideView(APIView):
    permission_classes = [IsStaff]
    target_type: str = ""

    def post(self, request, pk):
        target = services.unhide(self.target_type, pk)
        return Response({"target_type": self.target_type, "id": target.pk, "is_hidden": False})


_UNHIDE_SCHEMA = {"request": None, "responses": UnhideOutSerializer}


class ThreadUnhideView(_UnhideView):
    target_type = services.TARGET_THREAD

    @extend_schema(
        summary="스레드 숨김 해제 (staff)",
        parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="스레드 id")],
        **_UNHIDE_SCHEMA,
    )
    def post(self, request, pk):
        return super().post(request, pk)


class CommentUnhideView(_UnhideView):
    target_type = services.TARGET_COMMENT

    @extend_schema(
        summary="댓글 숨김 해제 (staff)",
        parameters=[OpenApiParameter("id", int, OpenApiParameter.PATH, description="댓글 id")],
        **_UNHIDE_SCHEMA,
    )
    def post(self, request, pk):
        return super().post(request, pk)
