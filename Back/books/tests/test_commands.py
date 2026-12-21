import json
from io import StringIO
from unittest import mock

import pytest
from django.core.management import CommandError, call_command

from accounts.models import Follow, User
from books.categorize import CATEGORIES
from books.models import Book, Category, ShelfEntry
from moderation.models import Report
from notifications.models import Notification
from threads.models import Comment, Thread, ThreadLike

pytestmark = pytest.mark.django_db


def book_record(pk, isbn, title, category=1, **fields):
    return {
        "model": "books.book",
        "pk": pk,
        "fields": {
            "title": title,
            "author": "저자 (지은이)",
            "description": "설명 &amp; 소개",
            "isbn13": isbn,
            "cover": f"http://image.aladin.co.kr/product/1/{pk}/coversum/x.jpg",
            "pubdate": "2021-05-01",
            "publisher": "출판사",
            "customerReviewRank": 9,
            "subTitle": "",
            "category": category,
            "like_users": [],
            **fields,
        },
    }


@pytest.fixture
def raw_file(tmp_path):
    records = [
        {"model": "books.category", "pk": 1, "fields": {"name": "소설"}},
        {"model": "books.category", "pk": 2, "fields": {"name": "시/에세이"}},
        book_record(10, "9780000000010", "평범한 소설 &lt;특별판&gt;"),
        book_record(11, "9780000000011", "원피스 105", publisher="대원씨아이(만화)"),
        book_record(12, "9780000000012", "2022 한국사능력검정시험 심화", category=2),
        book_record(13, "9780000000013", "BTS 액자 직소퍼즐 108피스 : 진"),
        book_record(14, "S000832736970", "ISBN 없는 세트"),
        book_record(15, "9780000000010", "중복 ISBN"),
        book_record(99, "9780000000099", "추천 도서", customerReviewRank=42, pubdate="bad"),
    ]
    path = tmp_path / "raw.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")
    return path


class TestImportBooks:
    def run(self, path, *args):
        out = StringIO()
        call_command("import_books", str(path), *args, stdout=out, stderr=StringIO())
        return out.getvalue()

    def test_imports_cleans_and_recategorizes(self, raw_file):
        output = self.run(raw_file, "--featured", "99")

        assert Book.objects.count() == 4  # goods, invalid isbn and duplicate skipped
        novel = Book.objects.get(isbn13="9780000000010")
        assert novel.title == "평범한 소설 <특별판>"
        assert novel.description == "설명 & 소개"
        assert novel.cover.endswith("/cover500/x.jpg")
        assert novel.cover.startswith("https://")
        assert novel.category.name == "소설"
        assert Book.objects.get(isbn13="9780000000011").category.name == "만화/웹툰"
        assert Book.objects.get(isbn13="9780000000012").category.name == "수험서/자격증"

        featured = Book.objects.get(isbn13="9780000000099")
        assert featured.is_featured is True
        assert featured.customer_review_rank == 10
        assert featured.pubdate is None
        assert Book.objects.filter(is_featured=True).count() == 1

        assert Category.objects.count() == len(CATEGORIES)
        assert Category.objects.get(name="만화/웹툰").slug == "comics"
        assert "굿즈 제외 1" in output
        assert "재분류 전 -> 후" in output

    def test_rerun_is_idempotent_upsert(self, raw_file):
        self.run(raw_file)
        Book.objects.filter(isbn13="9780000000010").update(title="바뀐 제목")

        output = self.run(raw_file)

        assert Book.objects.count() == 4
        assert Book.objects.get(isbn13="9780000000010").title == "평범한 소설 <특별판>"
        assert "생성 0, 갱신 4" in output

    def test_featured_resets_previous_flags(self, raw_file):
        self.run(raw_file, "--featured", "99")
        self.run(raw_file, "--featured", "10,11")
        assert set(Book.objects.filter(is_featured=True).values_list("isbn13", flat=True)) == {
            "9780000000010",
            "9780000000011",
        }

    def test_empty_featured_leaves_flags(self, raw_file):
        self.run(raw_file, "--featured", "99")
        self.run(raw_file, "--featured", "")
        assert Book.objects.filter(is_featured=True).count() == 1

    def test_keep_categories(self, raw_file):
        self.run(raw_file, "--keep-categories")
        assert Book.objects.get(isbn13="9780000000011").category.name == "소설"

    def test_missing_file(self, tmp_path):
        with pytest.raises(CommandError):
            self.run(tmp_path / "nope.json")

    def test_bad_featured(self, raw_file):
        with pytest.raises(CommandError):
            self.run(raw_file, "--featured", "a,b")


class TestSeedDemo:
    @pytest.fixture
    def books(self, raw_file):
        call_command("import_books", str(raw_file), stdout=StringIO())
        # enough books per favorite category for shelves/threads
        category = Category.objects.get(name="소설")
        Book.objects.bulk_create(
            Book(title=f"데모 {i}", author="a", isbn13=f"97811111111{i:02d}", category=category)
            for i in range(20)
        )

    def test_refuses_outside_debug(self, books, settings):
        settings.DEBUG = False
        with pytest.raises(CommandError, match="개발 환경"):
            call_command("seed_demo", stdout=StringIO())

    def test_requires_books(self, settings):
        settings.DEBUG = True
        with pytest.raises(CommandError, match="import_books"):
            call_command("seed_demo", stdout=StringIO())

    def test_seeds_and_is_idempotent(self, books):
        call_command("seed_demo", "--force", stdout=StringIO())
        snapshot = {
            "users": User.objects.count(),
            "threads": Thread.objects.count(),
            "comments": Comment.objects.count(),
            "likes": ThreadLike.objects.count(),
            "follows": Follow.objects.count(),
            "shelf": ShelfEntry.objects.count(),
            "reports": Report.objects.count(),
            "notifications": Notification.objects.count(),
            "reputation": sorted(User.objects.values_list("reputation", flat=True)),
        }

        admin = User.objects.get(username="admin")
        assert admin.is_staff
        assert admin.check_password("admin1234!")
        minji = User.objects.get(username="minji")
        assert minji.check_password("demo1234!")
        assert snapshot["users"] == 6
        assert snapshot["threads"] == 10
        assert snapshot["reports"] == 1
        assert minji.reputation > 0  # went through the gamification services

        call_command("seed_demo", "--force", stdout=StringIO())
        assert snapshot == {
            "users": User.objects.count(),
            "threads": Thread.objects.count(),
            "comments": Comment.objects.count(),
            "likes": ThreadLike.objects.count(),
            "follows": Follow.objects.count(),
            "shelf": ShelfEntry.objects.count(),
            "reports": Report.objects.count(),
            "notifications": Notification.objects.count(),
            "reputation": sorted(User.objects.values_list("reputation", flat=True)),
        }


class TestFetchAladin:
    KEY = "secret-ttb-key-123"

    def fake_response(self, items):
        response = mock.Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"item": items}
        return response

    def item(self, isbn, title, category_name="국내도서>소설/시/희곡>한국소설", **extra):
        return {
            "isbn13": isbn,
            "title": title,
            "author": "작가",
            "description": "&lt;설명&gt;",
            "cover": "https://image.aladin.co.kr/product/1/2/coversum/a.jpg",
            "pubDate": "2024-01-02",
            "publisher": "출판사",
            "customerReviewRank": 8,
            "subTitle": "",
            "categoryName": category_name,
            **extra,
        }

    def test_requires_key(self, settings):
        settings.ALADIN_TTB_KEY = ""
        with pytest.raises(CommandError, match="ALADIN_TTB_KEY"):
            call_command("fetch_aladin", stdout=StringIO())

    def test_writes_import_books_shape_without_leaking_key(self, settings, tmp_path):
        settings.ALADIN_TTB_KEY = self.KEY
        output = tmp_path / "raw.json"
        items = [
            self.item("9780000000001", "한국 소설"),
            self.item("9780000000002", "시집", category_name="국내도서>소설/시/희곡>한국시"),
            self.item("9780000000001", "중복"),
            self.item("9780000000003", "BTS 액자 직소퍼즐 108피스"),
        ]
        out, err = StringIO(), StringIO()
        with mock.patch("requests.Session.get", return_value=self.fake_response(items)) as get:
            call_command(
                "fetch_aladin",
                "--output",
                str(output),
                "--query-type",
                "Bestseller",
                "--pages",
                "1",
                "--sleep",
                "0",
                stdout=out,
                stderr=err,
            )

        assert get.call_args.kwargs["params"]["ttbkey"] == self.KEY
        assert self.KEY not in out.getvalue() + err.getvalue()
        records = json.loads(output.read_text(encoding="utf-8"))
        books = [r for r in records if r["model"] == "books.book"]
        assert [b["fields"]["isbn13"] for b in books] == ["9780000000001", "9780000000002"]
        assert books[0]["fields"]["cover"].endswith("/cover500/a.jpg")
        assert books[0]["fields"]["description"] == "<설명>"
        assert books[1]["fields"]["aladin_category"] == "국내도서>소설/시/희곡>한국시"

        # the output feeds straight into import_books
        call_command("import_books", str(output), "--featured", "", stdout=StringIO())
        assert Book.objects.get(isbn13="9780000000002").category.name == "시/에세이"

    def test_errors_are_redacted(self, settings, tmp_path):
        import requests

        settings.ALADIN_TTB_KEY = self.KEY
        error = requests.ConnectionError(f"failed GET https://x/?ttbkey={self.KEY}")
        err = StringIO()
        with mock.patch("requests.Session.get", side_effect=error):
            call_command(
                "fetch_aladin",
                "--output",
                str(tmp_path / "o.json"),
                "--query-type",
                "Bestseller",
                "--sleep",
                "0",
                stdout=StringIO(),
                stderr=err,
            )
        assert self.KEY not in err.getvalue()
        assert "***" in err.getvalue()

    def test_month_range(self):
        from books.management.commands.fetch_aladin import _month_range

        assert _month_range("2023-11:2024-02") == [(2023, 11), (2023, 12), (2024, 1), (2024, 2)]
        with pytest.raises(CommandError):
            _month_range("2024-02:2023-01")
