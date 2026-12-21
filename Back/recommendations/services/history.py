"""Recommendation history and feedback (spec §4.8)."""

from collections.abc import Sequence

from rest_framework.exceptions import NotFound, ValidationError

from books.models import Book, Category

from ..models import RecommendationFeedback, RecommendationLog
from .items import load_books_in_order
from .recommend import FALLBACK_REASONS, LOG_FALLBACK_KEY


def history_queryset(user):
    return RecommendationLog.objects.filter(user=user).order_by("-created_at", "-id")


def _book_ids(log: RecommendationLog) -> list[int]:
    ids = []
    for value in log.book_ids or []:
        try:
            ids.append(int(value))
        except (TypeError, ValueError):
            continue
    return ids


def build_history(logs: Sequence[RecommendationLog], user) -> list[dict]:
    """Entries for one page of logs in a fixed number of queries (books, feedback, categories).

    Items are rebuilt from ``book_ids`` + ``reasons``; deleted books are skipped. ``params``
    always carries ``category_name`` (current name, else the one stored with the log).
    """
    logs = list(logs)
    if not logs:
        return []
    books = {
        book.pk: book for book in load_books_in_order(i for log in logs for i in _book_ids(log))
    }
    feedback_rows = RecommendationFeedback.objects.filter(user=user, log__in=logs).values_list(
        "log_id", "book_id", "value"
    )
    votes = {(log_id, book_id): value for log_id, book_id, value in feedback_rows}
    category_ids = {log.params.get("category") for log in logs if isinstance(log.params, dict)}
    category_ids.discard(None)
    names = dict(Category.objects.filter(pk__in=category_ids).values_list("id", "name"))

    entries = []
    for log in logs:
        params = dict(log.params) if isinstance(log.params, dict) else {}
        fallback_reason = params.pop(LOG_FALLBACK_KEY, None)
        if log.source == RecommendationLog.Source.AI or fallback_reason not in FALLBACK_REASONS:
            fallback_reason = None  # logs written before the reason was stored stay null
        category_id = params.get("category")
        params["category_name"] = names.get(category_id) or params.get("category_name")
        reasons = log.reasons if isinstance(log.reasons, dict) else {}
        items = [
            {
                "book": books[book_id],
                "reason": reasons.get(str(book_id), ""),
                "feedback": votes.get((log.pk, book_id)),
            }
            for book_id in _book_ids(log)
            if book_id in books
        ]
        entries.append(
            {
                "id": log.pk,
                "params": params,
                "source": log.source,
                "fallback_reason": fallback_reason,
                "items": items,
                "created_at": log.created_at,
            }
        )
    return entries


def submit_feedback(user, log_id: int, book_id: int, value: int) -> RecommendationFeedback:
    """Upsert the reader's vote for one book of their own recommendation log."""
    log = RecommendationLog.objects.filter(pk=log_id, user=user).first()
    if log is None:
        raise NotFound("추천 기록을 찾을 수 없습니다.")
    if book_id not in _book_ids(log):
        raise ValidationError({"book_id": ["이 추천 결과에 없는 도서입니다."]})
    if not Book.objects.filter(pk=book_id).exists():
        raise NotFound("도서를 찾을 수 없습니다.")
    feedback, _ = RecommendationFeedback.objects.update_or_create(
        log=log, book_id=book_id, user=user, defaults={"value": value}
    )
    return feedback
