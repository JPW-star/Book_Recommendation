"""Report and moderation logic (spec §4.7).

* ``create_report``: users report a visible thread/comment that is not their own, once.
* ``resolve_report``: staff either hide the target (every PENDING report on it becomes
  RESOLVED and the author gets a CONTENT_HIDDEN notification) or dismiss one report.
* ``unhide``: staff make hidden content visible again.
"""

import logging

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import NotFound

from core.exceptions import ApiError, Conflict
from core.utils import josa
from notifications.models import Notification
from notifications.services import notify
from threads.models import Comment, Thread

from .models import Report

logger = logging.getLogger(__name__)

TARGET_THREAD = "thread"
TARGET_COMMENT = "comment"
TARGET_TYPES = (TARGET_THREAD, TARGET_COMMENT)

ACTION_HIDE = "hide"
ACTION_DISMISS = "dismiss"
ACTIONS = (ACTION_HIDE, ACTION_DISMISS)

_TARGET_LABEL = {TARGET_THREAD: "글", TARGET_COMMENT: "댓글"}


def _target_model(target_type: str):
    if target_type == TARGET_THREAD:
        return Thread
    if target_type == TARGET_COMMENT:
        return Comment
    raise ValueError(f"Unknown report target type: {target_type}")


def _target_not_found(target_type: str) -> NotFound:
    return NotFound(f"신고할 {josa(_TARGET_LABEL[target_type], '을/를')} 찾을 수 없습니다.")


def _visible_target(target_type: str, target_id: int):
    """The reportable target: exists and is not hidden (nor inside a hidden thread)."""
    if target_type == TARGET_THREAD:
        qs = Thread.objects.filter(is_hidden=False)
    else:
        qs = Comment.objects.filter(is_hidden=False, thread__is_hidden=False)
    target = qs.filter(pk=target_id).first()
    if target is None:
        raise _target_not_found(target_type)
    return target


def target_filter(target_type: str, target_id: int) -> Q:
    """``Q`` selecting reports about the given target."""
    if target_type == TARGET_THREAD:
        return Q(thread_id=target_id)
    if target_type == TARGET_COMMENT:
        return Q(comment_id=target_id)
    raise ValueError(f"Unknown report target type: {target_type}")


# ---------------------------------------------------------------------------
# users
# ---------------------------------------------------------------------------
def create_report(
    reporter, *, target_type: str, target_id: int, reason: str, detail: str = ""
) -> Report:
    """Report a thread/comment.

    Raises 404 when the target is missing or hidden, 400 ``own_content`` for one's own
    content and 409 ``conflict`` when ``reporter`` already reported it.
    """
    target = _visible_target(target_type, target_id)
    if target.user_id == reporter.pk:
        raise ApiError("own_content", "자신의 글이나 댓글은 신고할 수 없습니다.")

    already = Report.objects.filter(target_filter(target_type, target.pk), reporter=reporter)
    if already.exists():
        raise Conflict("이미 신고한 대상입니다.")

    fields = {TARGET_THREAD: target} if target_type == TARGET_THREAD else {TARGET_COMMENT: target}
    try:
        with transaction.atomic():
            report = Report.objects.create(
                reporter=reporter, reason=reason, detail=detail or "", **fields
            )
    except IntegrityError as exc:  # concurrent duplicate
        raise Conflict("이미 신고한 대상입니다.") from exc
    logger.info("report %s created on %s %s", report.pk, target_type, target.pk)
    return report


# ---------------------------------------------------------------------------
# staff
# ---------------------------------------------------------------------------
def resolve_report(report_id: int, staff, action: str) -> Report:
    """Resolve a PENDING report with ``hide`` or ``dismiss``. 409 when already handled."""
    if action not in ACTIONS:
        raise ValueError(f"Unknown moderation action: {action}")

    with transaction.atomic():
        report = (
            Report.objects.select_for_update(of=("self",))
            .select_related("thread__user", "comment__user", "comment__thread")
            .filter(pk=report_id)
            .first()
        )
        if report is None:
            raise NotFound("신고를 찾을 수 없습니다.")
        if report.status != Report.Status.PENDING:
            raise Conflict("이미 처리된 신고입니다.")

        now = timezone.now()
        if action == ACTION_DISMISS:
            report.status = Report.Status.DISMISSED
            report.resolved_by = staff
            report.resolved_at = now
            report.save(update_fields=["status", "resolved_by", "resolved_at"])
            logger.info("report %s dismissed by staff %s", report.pk, staff.pk)
            return report

        target_type = report.target_type
        target = report.thread if target_type == TARGET_THREAD else report.comment
        _hide(target, target_type)
        Report.objects.filter(
            target_filter(target_type, target.pk), status=Report.Status.PENDING
        ).update(status=Report.Status.RESOLVED, resolved_by=staff, resolved_at=now)
        report.status = Report.Status.RESOLVED
        report.resolved_by = staff
        report.resolved_at = now
        logger.info(
            "%s %s hidden by staff %s (report %s)", target_type, target.pk, staff.pk, report.pk
        )
        return report


def _hide(target, target_type: str) -> None:
    """Hide ``target`` and tell its author (only when it was visible before)."""
    changed = type(target).objects.filter(pk=target.pk, is_hidden=False).update(is_hidden=True)
    target.is_hidden = True
    if not changed:
        return
    thread = target if target_type == TARGET_THREAD else target.thread
    notify(
        target.user,
        Notification.Type.CONTENT_HIDDEN,
        thread=thread,
        comment=target if target_type == TARGET_COMMENT else None,
        payload={"target_type": target_type},
    )


def unhide(target_type: str, target_id: int):
    """Make a hidden thread/comment visible again (idempotent). 404 when it does not exist."""
    model = _target_model(target_type)
    target = model.objects.filter(pk=target_id).first()
    if target is None:
        raise NotFound(f"{josa(_TARGET_LABEL[target_type], '을/를')} 찾을 수 없습니다.")
    if target.is_hidden:
        model.objects.filter(pk=target.pk).update(is_hidden=False)
        target.is_hidden = False
        logger.info("%s %s unhidden", target_type, target.pk)
    return target
