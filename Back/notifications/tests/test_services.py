import pytest

from core.testing.factories import CommentFactory, ThreadFactory, UserFactory
from notifications.messages import render_message
from notifications.models import Notification
from notifications.services import notify

pytestmark = pytest.mark.django_db
T = Notification.Type


class TestNotify:
    def test_creates_notification(self):
        recipient, actor = UserFactory(), UserFactory()
        thread = ThreadFactory(user=recipient)
        comment = CommentFactory(thread=thread, user=actor)

        note = notify(recipient, T.THREAD_COMMENT, actor=actor, thread=thread, comment=comment)

        assert note is not None
        assert note.recipient == recipient
        assert note.actor == actor
        assert note.thread == thread
        assert note.comment == comment
        assert note.payload == {}
        assert note.is_read is False

    def test_never_notifies_self(self):
        user = UserFactory()
        assert notify(user, T.FOLLOW, actor=user) is None
        assert not Notification.objects.exists()

    def test_system_notification_without_actor(self):
        user = UserFactory()
        note = notify(user, T.LEVEL_UP, payload={"rank": "R2"})
        assert note.actor is None
        assert note.payload == {"rank": "R2"}

    def test_dedupes_unread_follow_and_like(self):
        recipient, actor = UserFactory(), UserFactory()
        thread = ThreadFactory(user=recipient)

        first = notify(recipient, T.THREAD_LIKE, actor=actor, thread=thread)
        again = notify(recipient, T.THREAD_LIKE, actor=actor, thread=thread)
        assert first.pk == again.pk

        Notification.objects.update(is_read=True)
        third = notify(recipient, T.THREAD_LIKE, actor=actor, thread=thread)
        assert third.pk != first.pk
        assert Notification.objects.count() == 2

    def test_comments_are_not_deduped(self):
        recipient, actor = UserFactory(), UserFactory()
        thread = ThreadFactory(user=recipient)
        notify(recipient, T.THREAD_COMMENT, actor=actor, thread=thread)
        notify(recipient, T.THREAD_COMMENT, actor=actor, thread=thread)
        assert Notification.objects.count() == 2

    def test_unknown_type(self):
        with pytest.raises(ValueError, match="Unknown notification type"):
            notify(UserFactory(), "NOPE")


class TestRenderMessage:
    @pytest.mark.parametrize(
        ("type_", "payload", "expected"),
        [
            (T.FOLLOW, {}, "alice님이 회원님을 팔로우하기 시작했습니다."),
            (T.THREAD_LIKE, {}, "alice님이 '좋은 책' 글을 좋아합니다."),
            (T.THREAD_COMMENT, {}, "alice님이 '좋은 책' 글에 댓글을 남겼습니다."),
            (T.LEVEL_UP, {"rank": "R2"}, "축하합니다! 등급이 '새싹'(으)로 올랐습니다."),
            (
                T.BADGE_ACQUIRED,
                {"badge": "THREAD_5", "name": "소통의 시작"},
                "새 배지 '소통의 시작'을(를) 획득했습니다.",
            ),
            (
                T.CONTENT_HIDDEN,
                {"target_type": "comment"},
                "회원님의 댓글이(가) 운영 정책에 따라 숨김 처리되었습니다.",
            ),
        ],
    )
    def test_messages(self, type_, payload, expected):
        actor = UserFactory(username="alice")
        thread = ThreadFactory(title="좋은 책")
        note = Notification.objects.create(
            recipient=UserFactory(), actor=actor, type=type_, thread=thread, payload=payload
        )
        assert render_message(note) == expected

    def test_deleted_actor_and_thread(self):
        note = Notification.objects.create(recipient=UserFactory(), type=T.THREAD_LIKE)
        assert render_message(note) == "알 수 없는 사용자님이 삭제된 글 글을 좋아합니다."

    def test_long_titles_are_shortened(self):
        thread = ThreadFactory(title="가" * 50)
        note = Notification.objects.create(
            recipient=UserFactory(), actor=UserFactory(), type=T.THREAD_LIKE, thread=thread
        )
        assert "…" in render_message(note)
