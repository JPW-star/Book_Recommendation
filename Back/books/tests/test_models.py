import pytest
from django.db import IntegrityError, transaction

from books.models import Book, ShelfEntry
from core.testing.factories import BookFactory, ShelfEntryFactory

pytestmark = pytest.mark.django_db


def test_isbn_is_unique():
    book = BookFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        BookFactory(isbn13=book.isbn13)


def test_review_rank_check_constraint():
    book = BookFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        Book.objects.filter(pk=book.pk).update(customer_review_rank=11)


@pytest.mark.parametrize("rating", [0, 6])
def test_shelf_rating_must_be_1_to_5(rating):
    with pytest.raises(IntegrityError), transaction.atomic():
        ShelfEntryFactory(rating=rating)


def test_shelf_rating_can_be_null_or_in_range():
    assert ShelfEntryFactory(rating=None).rating is None
    assert ShelfEntryFactory(rating=5, status=ShelfEntry.Status.READ).rating == 5


def test_one_shelf_entry_per_user_and_book():
    entry = ShelfEntryFactory()
    with pytest.raises(IntegrityError), transaction.atomic():
        ShelfEntryFactory(user=entry.user, book=entry.book)


def test_category_protects_books():
    from django.db.models import ProtectedError

    book = BookFactory()
    with pytest.raises(ProtectedError):
        book.category.delete()
