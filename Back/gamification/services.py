"""Reputation, rank, badge and attendance logic (spec §3).

Rules
-----
* Points: thread +10, comment +3, attendance +5 (once per KST day), like received +1
  (self-likes excluded). Deleting content / unliking removes the ledger row and the points.
* Every grant is a ``ReputationEvent`` row unique on (user, kind, object_id), so the same
  object can never pay twice (fixture loads, retries, double clicks...).
* Rank follows reputation thresholds (R2 50 / R3 200 / R4 500 / R5 1000) and never goes down.
* Badges are evaluated after relevant actions and are never taken away.
* No Django signals: views call the ``on_*`` hooks explicitly, inside their transaction.

Delete hooks (``on_thread_deleted`` / ``on_comment_deleted`` / ``on_account_deleted``) must be
called **before** the row is deleted, because they need the primary key and the related rows
that cascade away with it.
"""

import logging
from collections import defaultdict
from collections.abc import Iterable
from itertools import batched

from django.db import transaction
from django.db.models import F, Q, Value
from django.db.models.functions import Greatest
from django.utils import timezone

from accounts.models import Follow, User
from books.models import ShelfEntry
from notifications.models import Notification
from notifications.services import notify
from threads.models import Comment, Thread, ThreadLike

from .models import Attendance, Badge, ReputationEvent, UserBadge

logger = logging.getLogger(__name__)

Kind = ReputationEvent.Kind
Rule = Badge.Rule

POINTS = {
    Kind.THREAD: 10,
    Kind.COMMENT: 3,
    Kind.ATTENDANCE: 5,
    Kind.LIKE_RECEIVED: 1,
}

# highest first; rank never goes down
RANK_THRESHOLDS: list[tuple[str, int]] = [
    (User.Rank.R5, 1000),
    (User.Rank.R4, 500),
    (User.Rank.R3, 200),
    (User.Rank.R2, 50),
    (User.Rank.R1, 0),
]

# which badge rules can change after an event of each kind
_RULES_BY_KIND = {
    Kind.THREAD: [Rule.THREAD_COUNT],
    Kind.COMMENT: [Rule.COMMENT_COUNT],
    Kind.ATTENDANCE: [Rule.ATTENDANCE_COUNT],
    Kind.LIKE_RECEIVED: [],
}

_LIKE_ID_FACTOR = 10**10
_IN_CHUNK = 500  # keeps IN (...) lists far below SQLite's bound-parameter limit


def like_object_id(thread_id: int, liker_id: int) -> int:
    """Deterministic ledger key for "``liker_id`` liked ``thread_id``" (LIKE_RECEIVED).

    Lets ``on_thread_unliked`` find the event after the ThreadLike row is gone.
    """
    if not 0 < liker_id < _LIKE_ID_FACTOR:
        raise ValueError("liker_id out of range for like_object_id")
    return thread_id * _LIKE_ID_FACTOR + liker_id


def rank_for(reputation: int) -> str:
    for rank, threshold in RANK_THRESHOLDS:
        if reputation >= threshold:
            return rank
    return User.Rank.R1


# ---------------------------------------------------------------------------
# ledger
# ---------------------------------------------------------------------------
def award(user, kind: str, object_id: int | None, points: int) -> None:
    """Record a ledger event and add ``points``. Idempotent per (user, kind, object_id).

    Re-evaluates rank (LEVEL_UP notification) and the badges related to ``kind``.
    """
    with transaction.atomic():
        _, created = ReputationEvent.objects.get_or_create(
            user_id=user.pk, kind=kind, object_id=object_id, defaults={"points": points}
        )
        if not created:
            return
        User.objects.filter(pk=user.pk).update(reputation=F("reputation") + points)
        _sync_user(user)
        _recompute_rank(user)
        rules = _RULES_BY_KIND.get(kind)
        if rules:
            evaluate_badges(user, rules=rules)


def revoke(user, kind: str, object_id: int | None) -> None:
    """Delete the ledger event (if any) and take its points back. Rank never goes down."""
    with transaction.atomic():
        _revoke_events(
            ReputationEvent.objects.filter(user_id=user.pk, kind=kind, object_id=object_id)
        )
        _sync_user(user)


def _revoke_events(events) -> int:
    """Bulk revoke: delete the rows of ``events`` (a queryset) and take their points back.

    Points are subtracted only for rows this call actually deleted: the rows are locked and
    read first, then deleted by primary key per ``(user, points)`` group, and each group's
    delete count says how many of its points to take back. A concurrent or repeated revoke of
    the same events therefore never subtracts twice. Returns the number of deleted rows.
    """
    with transaction.atomic():
        rows = list(events.select_for_update().values_list("pk", "user_id", "points"))
        if not rows:
            return 0
        groups: dict[tuple[int, int], list[int]] = defaultdict(list)
        for pk, user_id, points in rows:
            groups[(user_id, points)].append(pk)
        totals: dict[int, int] = defaultdict(int)
        removed = 0
        for (user_id, points), pks in groups.items():
            deleted, _ = ReputationEvent.objects.filter(pk__in=pks).delete()
            totals[user_id] += deleted * points
            removed += deleted
        _subtract_points(totals)
    return removed


def _subtract_points(points_by_user: dict[int, int]) -> None:
    for user_id, points in points_by_user.items():
        if points:
            User.objects.filter(pk=user_id).update(
                reputation=Greatest(F("reputation") - points, Value(0))
            )


def _sync_user(user) -> None:
    """Refresh the counters this module changes on the caller's instance."""
    fresh = User.objects.filter(pk=user.pk).values("reputation", "rank", "attendance_count").get()
    for field, value in fresh.items():
        setattr(user, field, value)


def _recompute_rank(user) -> str | None:
    """Promote ``user`` if reputation crossed a threshold. Returns the new rank or None."""
    target = rank_for(user.reputation)
    if target <= user.rank:  # "R1" < "R2" < ... ; never demote
        return None
    updated = User.objects.filter(pk=user.pk, rank__lt=target).update(rank=target)
    user.rank = target
    if updated:
        notify(user, Notification.Type.LEVEL_UP, payload={"rank": str(target)})
        logger.info("user %s promoted to %s", user.pk, target)
        return target
    return None


# ---------------------------------------------------------------------------
# badges
# ---------------------------------------------------------------------------
def _count_for_rule(user, rule: str) -> int:
    match rule:
        case Rule.THREAD_COUNT:
            return Thread.objects.filter(user_id=user.pk).count()
        case Rule.COMMENT_COUNT:
            return Comment.objects.filter(user_id=user.pk).count()
        case Rule.ATTENDANCE_COUNT:
            return Attendance.objects.filter(user_id=user.pk).count()
        case Rule.READ_COUNT:
            return ShelfEntry.objects.filter(user_id=user.pk, status=ShelfEntry.Status.READ).count()
        case Rule.RATING_COUNT:
            return ShelfEntry.objects.filter(user_id=user.pk, rating__isnull=False).count()
        case Rule.FOLLOWER_COUNT:
            return Follow.objects.filter(following_id=user.pk).count()
    raise ValueError(f"Unknown badge rule: {rule}")


def evaluate_badges(user, rules: Iterable[str] | None = None) -> list[Badge]:
    """Grant every not-yet-owned badge whose threshold is met. Returns the new badges.

    ``rules`` limits evaluation to those rules (default: all). Sends BADGE_ACQUIRED per badge.
    """
    candidates = Badge.objects.exclude(user_badges__user_id=user.pk)
    if rules is not None:
        rules = list(rules)
        if not rules:
            return []
        candidates = candidates.filter(rule__in=rules)
    candidates = list(candidates)
    if not candidates:
        return []

    counts = {rule: _count_for_rule(user, rule) for rule in {b.rule for b in candidates}}
    granted: list[Badge] = []
    with transaction.atomic():
        for badge in candidates:
            if counts[badge.rule] < badge.threshold:
                continue
            _, created = UserBadge.objects.get_or_create(user_id=user.pk, badge=badge)
            if not created:
                continue
            granted.append(badge)
            notify(
                user,
                Notification.Type.BADGE_ACQUIRED,
                payload={"badge": badge.code, "name": badge.name, "icon": badge.icon},
            )
    return granted


# ---------------------------------------------------------------------------
# attendance
# ---------------------------------------------------------------------------
def record_attendance(user) -> bool:
    """Mark today's (Asia/Seoul) attendance. True only on the first call of the day."""
    today = timezone.localdate()
    with transaction.atomic():
        attendance, created = Attendance.objects.get_or_create(user_id=user.pk, date=today)
        if not created:
            return False
        User.objects.filter(pk=user.pk).update(attendance_count=F("attendance_count") + 1)
        award(user, Kind.ATTENDANCE, attendance.pk, POINTS[Kind.ATTENDANCE])
    return True


# ---------------------------------------------------------------------------
# domain hooks (call explicitly from views / services)
# ---------------------------------------------------------------------------
def _require_pk(obj, hook: str) -> int:
    if obj.pk is None:
        raise ValueError(f"{hook} needs a saved instance; call it before .delete()")
    return obj.pk


def on_thread_created(thread) -> None:
    award(thread.user, Kind.THREAD, _require_pk(thread, "on_thread_created"), POINTS[Kind.THREAD])


def on_thread_deleted(thread) -> None:
    """Revoke the thread's points, its received likes, and its comments' points.

    Call BEFORE ``thread.delete()`` (comments cascade with it). Received likes are found by
    their ledger key range (``like_object_id(thread, *)``), not through ``ThreadLike`` rows,
    so likes whose row already vanished (e.g. the liker's account was deleted) are revoked too.
    """
    thread_id = _require_pk(thread, "on_thread_deleted")
    owner_id = thread.user_id
    with transaction.atomic():
        _revoke_events(
            ReputationEvent.objects.filter(
                Q(user_id=owner_id, kind=Kind.THREAD, object_id=thread_id)
                | Q(
                    user_id=owner_id,
                    kind=Kind.LIKE_RECEIVED,
                    object_id__gte=thread_id * _LIKE_ID_FACTOR,
                    object_id__lt=(thread_id + 1) * _LIKE_ID_FACTOR,
                )
                | Q(
                    kind=Kind.COMMENT,
                    object_id__in=Comment.objects.filter(thread_id=thread_id).values("pk"),
                )
            )
        )
        _sync_user(thread.user)


def on_comment_created(comment) -> None:
    award(
        comment.user,
        Kind.COMMENT,
        _require_pk(comment, "on_comment_created"),
        POINTS[Kind.COMMENT],
    )


def on_comment_deleted(comment) -> None:
    """Call BEFORE ``comment.delete()``."""
    revoke(comment.user, Kind.COMMENT, _require_pk(comment, "on_comment_deleted"))


def on_thread_liked(thread, liker) -> None:
    if liker.pk == thread.user_id:
        return
    award(
        thread.user,
        Kind.LIKE_RECEIVED,
        like_object_id(thread.pk, liker.pk),
        POINTS[Kind.LIKE_RECEIVED],
    )


def on_thread_unliked(thread, liker) -> None:
    if liker.pk == thread.user_id:
        return
    revoke(thread.user, Kind.LIKE_RECEIVED, like_object_id(thread.pk, liker.pk))


def on_account_deleted(user) -> None:
    """Take back every point other users got through ``user``'s content and likes.

    Call BEFORE ``user.delete()`` (threads, comments and likes cascade with the account):

    * each of the user's threads goes through ``on_thread_deleted`` (row-locked), which also
      revokes the COMMENT points of everyone who commented on it;
    * the LIKE_RECEIVED points the user's likes gave to other authors are revoked (what
      ``on_thread_unliked`` would do for each like).

    The user's own events (their threads, comments, attendance, received likes) cascade with the
    account; nobody else's points depend on the user's comments.
    """
    user_id = _require_pk(user, "on_account_deleted")
    with transaction.atomic():
        threads = Thread.objects.select_for_update(of=("self",)).filter(user_id=user_id)
        for thread in threads.select_related("user").order_by("pk"):
            on_thread_deleted(thread)
        liked = ThreadLike.objects.filter(user_id=user_id).values_list("thread_id", flat=True)
        object_ids = [like_object_id(thread_id, user_id) for thread_id in liked]
        for chunk in batched(object_ids, _IN_CHUNK):
            _revoke_events(
                ReputationEvent.objects.filter(
                    kind=Kind.LIKE_RECEIVED, object_id__in=chunk
                ).exclude(user_id=user_id)
            )


def on_follow(follower, following) -> None:
    """Evaluate FOLLOWER_COUNT badges for the followed user."""
    evaluate_badges(following, rules=[Rule.FOLLOWER_COUNT])


def on_shelf_changed(user) -> None:
    """Evaluate READ_COUNT / RATING_COUNT badges after a shelf upsert."""
    evaluate_badges(user, rules=[Rule.READ_COUNT, Rule.RATING_COUNT])
