import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from core.testing.factories import CommentFactory, ThreadFactory, ThreadLikeFactory
from threads.models import COMMENT_MAX_LENGTH, Comment, Thread

pytestmark = pytest.mark.django_db


def test_comment_str_makes_no_queries(django_assert_num_queries):
    comment = Comment.objects.get(pk=CommentFactory(content="좋은 글이에요").pk)
    with django_assert_num_queries(0):
        text = str(comment)
    assert "좋은 글이에요" in text


def test_comment_length_validator():
    comment = CommentFactory.build(content="x" * (COMMENT_MAX_LENGTH + 1))
    with pytest.raises(ValidationError):
        comment.full_clean(exclude=["thread", "user"])


def test_like_is_unique_per_user():
    like = ThreadLikeFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        ThreadLikeFactory(user=like.user, thread=like.thread)


def test_book_with_threads_is_protected():
    thread = ThreadFactory()
    with pytest.raises(ProtectedError):
        thread.book.delete()


def test_default_orderings():
    old = ThreadFactory()
    new = ThreadFactory()
    assert list(Thread.objects.all())[:2] == [new, old]
    first = CommentFactory(thread=old)
    second = CommentFactory(thread=old)
    assert list(old.comments.all()) == [first, second]
