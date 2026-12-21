"""Point revocation on account / thread deletion, and revoke idempotency (spec §3)."""

import pytest

from accounts.models import User
from accounts.services import delete_account
from core.testing.factories import BookFactory, UserFactory
from gamification import services
from gamification.models import ReputationEvent
from threads import services as thread_services
from threads.models import ThreadLike

pytestmark = pytest.mark.django_db
Kind = ReputationEvent.Kind


def rep(user) -> int:
    return User.objects.get(pk=user.pk).reputation


def new_thread(author):
    return thread_services.create_thread(author, book=BookFactory(), title="t", content="c")


class TestAccountDeletion:
    def test_commenters_lose_points_for_comments_on_the_deleted_users_threads(self):
        author, commenter = UserFactory(), UserFactory()
        thread = new_thread(author)
        thread_services.create_comment(thread, commenter, content="hi")
        own_thread = new_thread(commenter)
        assert rep(commenter) == 13

        delete_account(author)

        assert rep(commenter) == 10  # the comment is gone, its +3 too
        assert not ReputationEvent.objects.filter(user=commenter, kind=Kind.COMMENT).exists()
        assert ReputationEvent.objects.filter(
            user=commenter, kind=Kind.THREAD, object_id=own_thread.pk
        ).exists()

    def test_authors_lose_the_likes_the_deleted_user_gave(self):
        owner, liker, other_liker = UserFactory(), UserFactory(), UserFactory()
        thread = new_thread(owner)
        thread_services.like_thread(thread, liker)
        thread_services.like_thread(thread, other_liker)
        assert rep(owner) == 12

        delete_account(liker)

        assert rep(owner) == 11
        remaining = ReputationEvent.objects.filter(user=owner, kind=Kind.LIKE_RECEIVED)
        assert list(remaining.values_list("object_id", flat=True)) == [
            services.like_object_id(thread.pk, other_liker.pk)
        ]

    def test_thread_deleted_after_the_likers_account_still_revokes_everything(self):
        owner, liker = UserFactory(), UserFactory()
        thread = new_thread(owner)
        thread_services.like_thread(thread, liker)
        delete_account(liker)

        thread_services.delete_thread(thread)

        assert rep(owner) == 0
        assert not ReputationEvent.objects.filter(user=owner).exists()

    def test_orphaned_like_events_are_revoked_with_the_thread(self):
        """A like row that vanished without its hook (old data) is found by its ledger key."""
        owner, liker = UserFactory(), UserFactory()
        thread = new_thread(owner)
        thread_services.like_thread(thread, liker)
        ThreadLike.objects.filter(thread=thread).delete()  # no hook
        assert rep(owner) == 11

        thread_services.delete_thread(thread)

        assert rep(owner) == 0
        assert not ReputationEvent.objects.filter(user=owner).exists()

    def test_like_range_does_not_touch_neighbouring_threads(self):
        owner, liker = UserFactory(), UserFactory()
        first, second = new_thread(owner), new_thread(owner)
        thread_services.like_thread(first, liker)
        thread_services.like_thread(second, liker)

        thread_services.delete_thread(first)

        assert rep(owner) == 11  # second thread (+10) and its like (+1)
        second_like = services.like_object_id(second.pk, liker.pk)
        assert ReputationEvent.objects.filter(
            user=owner, kind=Kind.LIKE_RECEIVED, object_id=second_like
        ).exists()

    def test_deleting_an_account_without_content_is_fine(self):
        user = UserFactory()
        delete_account(user)
        assert not User.objects.filter(pk=user.pk).exists()


class TestRevokeIsIdempotent:
    def test_thread_hook_twice_subtracts_once(self):
        owner, commenter = UserFactory(), UserFactory()
        thread = new_thread(owner)
        thread_services.create_comment(thread, commenter, content="hi")
        new_thread(owner)  # +10 that must stay

        services.on_thread_deleted(thread)
        services.on_thread_deleted(thread)

        assert rep(owner) == 10
        assert rep(commenter) == 0

    def test_revoke_twice_subtracts_once(self):
        user = UserFactory()
        services.award(user, Kind.COMMENT, 1, 3)
        services.award(user, Kind.COMMENT, 2, 3)

        services.revoke(user, Kind.COMMENT, 1)
        services.revoke(user, Kind.COMMENT, 1)

        assert rep(user) == 3

    def test_delete_thread_twice_is_a_no_op(self):
        owner = UserFactory()
        thread = new_thread(owner)
        new_thread(owner)

        assert thread_services.delete_thread(thread) is True
        assert thread_services.delete_thread(thread) is False

        assert rep(owner) == 10

    def test_points_follow_rows_actually_deleted(self, monkeypatch):
        """If a row disappears between the locked read and the delete, it is not subtracted."""
        user = UserFactory()
        services.award(user, Kind.COMMENT, 1, 3)
        services.award(user, Kind.COMMENT, 2, 3)
        original_delete = type(ReputationEvent.objects.all()).delete
        state = {"first": True}

        def racing_delete(queryset):
            if state["first"]:  # a concurrent revoke removes object 1 first
                state["first"] = False
                ReputationEvent.objects.filter(user=user, object_id=1).delete()
            return original_delete(queryset)

        monkeypatch.setattr(type(ReputationEvent.objects.all()), "delete", racing_delete)

        removed = services._revoke_events(ReputationEvent.objects.filter(user=user))

        assert removed == 1
        assert rep(user) == 3  # only the row this call deleted (object 2) was subtracted
