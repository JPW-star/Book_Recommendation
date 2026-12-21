"""Read-side querysets for the staff report queue (spec §4.7). Fixed query count."""

from django.db.models import OuterRef, Q, QuerySet

from core.db import SubqueryCount

from .models import Report


def report_queue(status: str | None = Report.Status.PENDING) -> QuerySet[Report]:
    """Reports (newest first) with target/reporter joined and ``report_count``.

    ``report_count`` is the number of PENDING reports about the same target. A NULL outer
    ``thread_id``/``comment_id`` never equals anything in SQL, so one subquery covers both
    target types.
    """
    same_target_pending = Report.objects.filter(status=Report.Status.PENDING).filter(
        Q(thread_id=OuterRef("thread_id")) | Q(comment_id=OuterRef("comment_id"))
    )
    qs = Report.objects.all()
    if status:
        qs = qs.filter(status=status)
    return (
        qs.select_related("reporter", "resolved_by", "thread__user", "comment__user")
        .annotate(report_count=SubqueryCount(same_target_pending))
        .order_by("-created_at", "-id")
    )
