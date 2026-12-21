"""Fetch book lists from the Aladin Open API into a raw JSON file that ``import_books`` reads.

    python manage.py fetch_aladin --output fixtures/aladin_raw.json
    python manage.py fetch_aladin --months 2023-01:2023-12 --pages 5 --target 3000

Reads ``settings.ALADIN_TTB_KEY`` (env ``ALADIN_TTB_KEY``). The key is never printed or logged.
Output shape: Django-fixture-like records ``books.category`` + ``books.book`` with the same
legacy field names as ``fixtures/master_data.json`` plus ``aladin_category`` (Aladin
``categoryName``), which ``import_books`` uses for better categorization.
"""

import json
import time
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from books.categorize import CATEGORIES, ETC, categorize, is_goods
from books.cleaning import clean_text, normalize_isbn13, upscale_cover

API_URL = "https://www.aladin.co.kr/ttb/api/ItemList.aspx"
QUERY_TYPES = ("Bestseller", "BlogBest", "ItemEditorChoice", "ItemNewSpecial", "ItemNewAll")
DEFAULT_QUERY_TYPES = ("Bestseller", "BlogBest", "ItemEditorChoice", "ItemNewSpecial")
PAGE_SIZE = 50


def _month_range(spec: str) -> list[tuple[int, int]]:
    """``"2023-01:2023-03"`` -> [(2023, 1), (2023, 2), (2023, 3)]"""
    try:
        start_raw, end_raw = spec.split(":")
        start = date.fromisoformat(f"{start_raw}-01")
        end = date.fromisoformat(f"{end_raw}-01")
    except ValueError as exc:
        raise CommandError("--months 형식은 YYYY-MM:YYYY-MM 입니다.") from exc
    if start > end:
        raise CommandError("--months 시작이 끝보다 늦습니다.")
    months = []
    year, month = start.year, start.month
    while (year, month) <= (end.year, end.month):
        months.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


class Command(BaseCommand):
    help = "알라딘 Open API에서 도서 목록을 받아 import_books 입력 형식(JSON)으로 저장합니다."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output",
            default=str(Path(settings.BASE_DIR) / "fixtures" / "aladin_raw.json"),
            help="저장할 JSON 경로",
        )
        parser.add_argument(
            "--query-type",
            nargs="*",
            choices=QUERY_TYPES,
            default=list(DEFAULT_QUERY_TYPES),
            help="ItemList QueryType 목록",
        )
        parser.add_argument("--pages", type=int, default=20, help="QueryType/월마다 최대 페이지 수")
        parser.add_argument(
            "--months",
            default="",
            help="월별 베스트셀러(셋째 주) 범위 YYYY-MM:YYYY-MM. 지정하면 --query-type 대신 사용",
        )
        parser.add_argument("--target", type=int, default=0, help="모을 최대 권수 (0=제한 없음)")
        parser.add_argument("--sleep", type=float, default=0.2, help="요청 간 대기(초)")
        parser.add_argument("--timeout", type=float, default=10.0)

    def handle(self, *args, **options):
        key = settings.ALADIN_TTB_KEY
        if not key:
            raise CommandError("ALADIN_TTB_KEY가 설정되지 않았습니다 (Back/.env).")
        self._key = key
        self._session = requests.Session()
        self._timeout = options["timeout"]
        self._sleep = max(0.0, options["sleep"])

        target = max(0, options["target"])
        pages = max(1, options["pages"])
        seen: set[str] = set()
        books: list[dict] = []
        skipped_goods = 0

        for item in self._iter_items(options, pages):
            isbn = normalize_isbn13(item.get("isbn13"))
            title = clean_text(item.get("title"), 300)
            if not isbn or not title or isbn in seen:
                continue
            if is_goods(title):
                skipped_goods += 1
                continue
            seen.add(isbn)
            books.append(self._to_record(len(books) + 1, isbn, title, item))
            if target and len(books) >= target:
                break

        output = Path(options["output"])
        output.parent.mkdir(parents=True, exist_ok=True)
        records = self._category_records() + books
        output.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
        self.stdout.write(
            self.style.SUCCESS(f"{len(books)}권 저장 (굿즈 제외 {skipped_goods}권): {output}")
        )

    # ------------------------------------------------------------------
    def _iter_items(self, options, pages: int) -> Iterator[dict]:
        if options["months"]:
            for year, month in _month_range(options["months"]):
                params = {"QueryType": "Bestseller", "Year": year, "Month": month, "Week": 3}
                yield from self._iter_pages(params, pages, label=f"Bestseller {year}-{month:02d}")
        else:
            for query_type in options["query_type"]:
                yield from self._iter_pages({"QueryType": query_type}, pages, label=query_type)

    def _iter_pages(self, extra_params: dict, pages: int, label: str) -> Iterator[dict]:
        for page in range(1, pages + 1):
            items = self._fetch_page({**extra_params, "start": page})
            if items is None:
                self.stderr.write(f"{label} {page}페이지 요청 실패, 다음 목록으로 넘어갑니다.")
                return
            self.stdout.write(f"{label} {page}페이지: {len(items)}권")
            yield from items
            if len(items) < PAGE_SIZE:
                return
            if self._sleep:
                time.sleep(self._sleep)

    def _fetch_page(self, params: dict) -> list[dict] | None:
        query = {
            "ttbkey": self._key,
            "MaxResults": PAGE_SIZE,
            "SearchTarget": "Book",
            "output": "js",
            "Version": "20131101",
            "Cover": "Big",
            **params,
        }
        try:
            response = self._session.get(API_URL, params=query, timeout=self._timeout)
            response.raise_for_status()
            data = response.json()
        except (requests.RequestException, ValueError) as exc:
            self.stderr.write(f"알라딘 API 오류: {self._redact(exc)}")
            return None
        if isinstance(data, dict) and data.get("errorMessage"):
            self.stderr.write(f"알라딘 API 오류: {self._redact(data['errorMessage'])}")
            return None
        items = data.get("item") if isinstance(data, dict) else None
        return items if isinstance(items, list) else []

    def _redact(self, value) -> str:
        """Exception texts can contain the request URL (and therefore the key)."""
        text = (
            str(value) if not isinstance(value, Exception) else f"{type(value).__name__}: {value}"
        )
        return text.replace(self._key, "***") if self._key else text

    @staticmethod
    def _category_records() -> list[dict]:
        return [
            {"model": "books.category", "pk": c.order, "fields": {"name": c.name}}
            for c in CATEGORIES
        ]

    @staticmethod
    def _to_record(pk: int, isbn: str, title: str, item: dict) -> dict:
        aladin_category = str(item.get("categoryName") or "")
        publisher = clean_text(item.get("publisher"), 100)
        name = categorize(title, publisher, aladin_category=aladin_category) or ETC
        category_pk = next(c.order for c in CATEGORIES if c.name == name)
        return {
            "model": "books.book",
            "pk": pk,
            "fields": {
                "title": title,
                "author": clean_text(item.get("author"), 300),
                "description": clean_text(item.get("description")),
                "isbn13": isbn,
                "cover": upscale_cover(item.get("cover")),
                "pubdate": str(item.get("pubDate") or "")[:10],
                "publisher": publisher,
                "customerReviewRank": item.get("customerReviewRank") or 0,
                "subTitle": clean_text(item.get("subTitle"), 300),
                "category": category_pk,
                "aladin_category": aladin_category,
            },
        }
