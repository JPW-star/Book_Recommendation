import json
from io import StringIO

import pytest
from django.core.management import CommandError, call_command

from books.categorize import CATEGORIES
from books.models import Book, Category, ShelfEntry

pytestmark = pytest.mark.django_db

POETRY_DESCRIPTION = "창비시선 446권. 안희연 시인의 세번째 시집."


@pytest.fixture
def categories():
    return {
        d.name: Category.objects.create(name=d.name, slug=d.slug, order=d.order) for d in CATEGORIES
    }


def make_book(isbn, title, category, *, publisher="출판사", description=""):
    return Book.objects.create(
        isbn13=isbn,
        title=title,
        author="저자 (지은이)",
        publisher=publisher,
        description=description,
        category=category,
    )


@pytest.fixture
def books(categories, user):
    novel = categories["소설"]
    poetry = make_book(
        "9780000000001", "여름 언덕에서 배운 것", novel, description=POETRY_DESCRIPTION
    )
    science = make_book(
        "9780000000002", "코스모스", novel, publisher="사이언스북스", description="우주 교양서"
    )
    real_novel = make_book("9780000000003", "밝은 밤", novel, description="첫 장편소설.")
    humanities = make_book(  # trusted label: kept even though the blurb mentions 소설
        "9780000000004", "소설의 이론", categories["인문/사회/역사"], description="소설 비평"
    )
    ShelfEntry.objects.create(user=user, book=science, status=ShelfEntry.Status.READ, rating=5)
    return {"poetry": poetry, "science": science, "novel": real_novel, "humanities": humanities}


def run(*args):
    out = StringIO()
    call_command("recategorize_books", *args, stdout=out)
    return out.getvalue()


def category_of(book):
    return Book.objects.get(pk=book.pk).category.name


def test_dry_run_reports_but_does_not_write(books):
    output = run()

    assert "[dry-run] scanned 4 books, 2 change category" in output
    assert "novel -> poem-essay: 1" in output
    assert "novel -> science-it: 1" in output
    assert "nothing written" in output
    assert output.isascii()
    assert category_of(books["poetry"]) == "소설"
    assert category_of(books["science"]) == "소설"


def test_apply_writes_and_keeps_user_data(books, user):
    output = run("--apply")

    assert "updated 2 books" in output
    assert category_of(books["poetry"]) == "시/에세이"
    assert category_of(books["science"]) == "과학/IT"
    assert category_of(books["novel"]) == "소설"
    assert category_of(books["humanities"]) == "인문/사회/역사"
    entry = ShelfEntry.objects.get(user=user, book=books["science"])
    assert entry.rating == 5
    assert Book.objects.count() == 4


def test_apply_is_idempotent(books):
    run("--apply")
    snapshot = dict(Book.objects.values_list("pk", "category_id"))

    output = run("--apply")

    assert "scanned 4 books, 0 change category" in output
    assert "updated 0 books" in output
    assert dict(Book.objects.values_list("pk", "category_id")) == snapshot


def test_missing_target_category_is_created_only_on_apply():
    novel = Category.objects.create(name="소설", slug="novel", order=1)
    book = make_book("9780000000009", "윤동주 시집", novel)

    assert "novel -> poem-essay: 1" in run()
    assert not Category.objects.filter(name="시/에세이").exists()

    run("--apply")
    assert category_of(book) == "시/에세이"
    assert Category.objects.get(name="시/에세이").slug == "poem-essay"


def test_source_json_aladin_path_wins(books, tmp_path):
    """With --source, a book's Aladin path is used exactly as import_books would."""
    records = [
        {"model": "books.category", "pk": 1, "fields": {"name": "소설"}},
        {
            "model": "books.book",
            "pk": 1,
            "fields": {
                "isbn13": books["poetry"].isbn13,
                "category": 1,
                "aladin_category": "국내도서>소설/시/희곡>한국소설>2000년대 한국소설",
            },
        },
    ]
    source = tmp_path / "source.json"
    source.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    run("--source", str(source), "--apply")

    assert category_of(books["poetry"]) == "소설"  # the path says novel
    assert category_of(books["science"]) == "과학/IT"  # not in the source: DB label is used


def test_missing_source(tmp_path):
    with pytest.raises(CommandError):
        run("--source", str(tmp_path / "nope.json"))
