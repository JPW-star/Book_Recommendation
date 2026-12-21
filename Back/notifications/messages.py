"""Server-rendered Korean sentences for notifications (``Notification.message`` in spec §4.1).

``render_message`` only reads already-loaded relations; select_related("actor", "thread")
in list queries to keep it query-free.
"""

from accounts.models import User
from core.utils import josa

from .models import Notification

_UNKNOWN_USER = "알 수 없는 사용자"
_DELETED_THREAD = "삭제된 글"


def _quote(title: str, limit: int = 30) -> str:
    title = title or ""
    if len(title) > limit:
        title = title[: limit - 1] + "…"
    return f"'{title}'"


def render_message(notification: Notification) -> str:
    n = notification
    actor = n.actor.username if n.actor_id and n.actor else _UNKNOWN_USER
    thread_title = _quote(n.thread.title) if n.thread_id and n.thread else _DELETED_THREAD
    payload = n.payload or {}

    match n.type:
        case Notification.Type.FOLLOW:
            return f"{actor}님이 회원님을 팔로우하기 시작했습니다."
        case Notification.Type.THREAD_LIKE:
            return f"{actor}님이 {thread_title} 글을 좋아합니다."
        case Notification.Type.THREAD_COMMENT:
            return f"{actor}님이 {thread_title} 글에 댓글을 남겼습니다."
        case Notification.Type.LEVEL_UP:
            rank = payload.get("rank", "")
            label = User.Rank(rank).label if rank in User.Rank.values else rank
            quoted = josa(f"'{label}'", "으로/로")
            return f"축하합니다! 등급이 {quoted} 올랐습니다."
        case Notification.Type.BADGE_ACQUIRED:
            name = payload.get("name") or payload.get("badge", "")
            quoted = josa(f"'{name}'", "을/를")
            return f"새 배지 {quoted} 획득했습니다."
        case Notification.Type.CONTENT_HIDDEN:
            kind = "댓글" if payload.get("target_type") == "comment" else "글"
            return f"회원님의 {josa(kind, '이/가')} 운영 정책에 따라 숨김 처리되었습니다."
    return "새 알림이 있습니다."
