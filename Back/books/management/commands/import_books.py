"""Import the raw Aladin export (``books.category`` / ``books.book`` records) into the new schema.

    python manage.py import_books fixtures/master_data.json [--featured 99,3892,777]

* unescapes HTML entities and normalizes whitespace, truncating to the column sizes
* re-categorizes (see ``books.categorize``) and skips goods
* upgrades Aladin cover URLs to the 500px variant
* upserts by ``isbn13`` in bulk (re-running is safe)
* ``--featured`` takes ORIGINAL pks from the JSON (they are not our pks)
"""

import json
import logging
from collections import Counter
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from books.categorize import CATEGORIES, CATEGORY_NAMES, ETC, categorize, is_goods
from books.cleaning import (
    clamp_review_rank,
    clean_text,
    normalize_isbn13,
    parse_pubdate,
    upscale_cover,
)
from books.models import Book, Category

logger = logging.getLogger(__name__)

DEFAULT_FEATURED = "99,3892,777"
UPDATE_FIELDS = [
    "title",
    "subtitle",
    "author",
    "publisher",
    "description",
    "cover",
    "pubdate",
    "customer_review_rank",
    "category",
]


def _field(fields: dict, *names, default=None):
    """First present key among legacy camelCase / new snake_case names."""
    for name in names:
        if name in fields and fields[name] is not None:
            return fields[name]
    return default


class Command(BaseCommand):
    help = "원본 도서 JSON을 정제·재분류해 isbn13 기준으로 upsert합니다."

    def add_arguments(self, parser):
        parser.add_argument(
            "path",
            nargs="?",
            default=str(Path(settings.BASE_DIR) / "fixtures" / "master_data.json"),
            help="입력 JSON 경로 (기본: fixtures/master_data.json)",
        )
        parser.add_argument(
            "--featured",
            default=DEFAULT_FEATURED,
            help="메인 추천으로 지정할 원본 pk 목록 (쉼표 구분, 빈 문자열이면 변경 안 함)",
        )
        parser.add_argument("--batch-size", type=int, default=500)
        parser.add_argument(
            "--keep-categories",
            action="store_true",
            help="재분류하지 않고 원본 카테고리를 그대로 사용",
        )

    def handle(self, *args, **options):
        path = Path(options["path"])
        if not path.is_absolute() and not path.exists():
            path = Path(settings.BASE_DIR) / path
        if not path.exists():
            raise CommandError(f"파일을 찾을 수 없습니다: {path}")
        try:
            records = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CommandError(f"JSON을 읽을 수 없습니다: {exc}") from exc
        if not isinstance(records, list):
            raise CommandError("최상위가 배열인 Django fixture 형식이어야 합니다.")

        featured_pks = self._parse_featured(options["featured"])

        source_category_names: dict[int, str] = {}
        book_records = []
        for record in records:
            model = str(record.get("model", "")).lower()
            if model == "books.category":
                source_category_names[record.get("pk")] = clean_text(
                    record.get("fields", {}).get("name"), 50
                )
            elif model == "books.book":
                book_records.append(record)

        with transaction.atomic():
            categories = self._ensure_categories(source_category_names.values())
            stats = self._import_books(
                book_records,
                source_category_names,
                categories,
                recategorize=not options["keep_categories"],
                batch_size=max(1, options["batch_size"]),
                featured_pks=featured_pks,
            )
        self._report(stats)

    # ------------------------------------------------------------------
    def _parse_featured(self, raw: str) -> list[int] | None:
        raw = (raw or "").strip()
        if not raw:
            return None
        try:
            return [int(part) for part in raw.split(",") if part.strip()]
        except ValueError as exc:
            raise CommandError("--featured는 쉼표로 구분한 정수 pk 목록이어야 합니다.") from exc

    def _ensure_categories(self, extra_names) -> dict[str, Category]:
        for definition in CATEGORIES:
            Category.objects.update_or_create(
                name=definition.name,
                defaults={"slug": definition.slug, "order": definition.order},
            )
        next_order = len(CATEGORIES) + 1
        for name in extra_names:
            if name and name not in CATEGORY_NAMES:
                Category.objects.get_or_create(
                    name=name,
                    defaults={"slug": slugify(name, allow_unicode=True), "order": next_order},
                )
                next_order += 1
        return {category.name: category for category in Category.objects.all()}

    def _import_books(
        self,
        book_records,
        source_category_names,
        categories,
        *,
        recategorize: bool,
        batch_size: int,
        featured_pks,
    ) -> dict:
        before, after = Counter(), Counter()
        skipped = Counter()
        pk_to_isbn: dict[int, str] = {}
        rows: dict[str, Book] = {}

        for record in book_records:
            fields = record.get("fields") or {}
            isbn = normalize_isbn13(_field(fields, "isbn13"))
            title = clean_text(_field(fields, "title", default=""), 300)
            if not isbn or not title:
                skipped["invalid"] += 1
                continue
            if is_goods(title):
                skipped["goods"] += 1
                continue

            publisher = clean_text(_field(fields, "publisher", default=""), 100)
            description = clean_text(_field(fields, "description", default=""))
            source_name = source_category_names.get(_field(fields, "category")) or ETC
            if recategorize:
                target_name = categorize(
                    title,
                    publisher,
                    current=source_name,
                    aladin_category=_field(fields, "aladin_category", "categoryName"),
                    description=description,
                )
            else:
                target_name = source_name
            category = categories.get(target_name) or categories[ETC]

            if record.get("pk") is not None:
                pk_to_isbn[record["pk"]] = isbn
            if isbn in rows:  # first occurrence wins
                skipped["duplicate_isbn"] += 1
                continue
            before[source_name] += 1
            after[category.name] += 1

            rows[isbn] = Book(
                isbn13=isbn,
                title=title,
                subtitle=clean_text(_field(fields, "subTitle", "subtitle", default=""), 300),
                author=clean_text(_field(fields, "author", default=""), 300),
                publisher=publisher,
                description=description,
                cover=upscale_cover(_field(fields, "cover", default="")),
                pubdate=parse_pubdate(_field(fields, "pubdate", "pubDate")),
                customer_review_rank=clamp_review_rank(
                    _field(fields, "customerReviewRank", "customer_review_rank", default=0)
                ),
                category=category,
            )

        existing = set(Book.objects.filter(isbn13__in=rows.keys()).values_list("isbn13", flat=True))
        objs = list(rows.values())
        for start in range(0, len(objs), batch_size):
            Book.objects.bulk_create(
                objs[start : start + batch_size],
                update_conflicts=True,
                unique_fields=["isbn13"],
                update_fields=UPDATE_FIELDS,
            )

        featured_count = None
        if featured_pks is not None:
            featured_isbns = [pk_to_isbn[pk] for pk in featured_pks if pk in pk_to_isbn]
            missing = [pk for pk in featured_pks if pk not in pk_to_isbn]
            if missing:
                self.stderr.write(f"경고: --featured 원본 pk를 찾지 못했습니다: {missing}")
            Book.objects.filter(is_featured=True).exclude(isbn13__in=featured_isbns).update(
                is_featured=False
            )
            featured_count = Book.objects.filter(isbn13__in=featured_isbns).update(is_featured=True)

        return {
            "source_total": len(book_records),
            "created": len(rows) - len(existing),
            "updated": len(existing),
            "skipped": skipped,
            "before": before,
            "after": after,
            "featured": featured_count,
        }

    def _report(self, stats: dict) -> None:
        out = self.stdout
        skipped = stats["skipped"]
        out.write(
            f"원본 {stats['source_total']}권 -> 생성 {stats['created']}, 갱신 {stats['updated']}, "
            f"굿즈 제외 {skipped['goods']}, 잘못된 항목 {skipped['invalid']}, "
            f"중복 ISBN {skipped['duplicate_isbn']}"
        )
        if stats["featured"] is not None:
            out.write(f"메인 추천 도서: {stats['featured']}권")
        out.write("카테고리별 도서 수 (재분류 전 -> 후):")
        extra = (set(stats["before"]) | set(stats["after"])) - CATEGORY_NAMES
        names = [c.name for c in CATEGORIES] + sorted(extra)
        for name in names:
            before, after = stats["before"].get(name, 0), stats["after"].get(name, 0)
            delta = after - before
            out.write(f"  {name:<10} {before:>5} -> {after:>5} ({delta:+d})")
        out.write(self.style.SUCCESS(f"완료: 도서 {Book.objects.count()}권"))
