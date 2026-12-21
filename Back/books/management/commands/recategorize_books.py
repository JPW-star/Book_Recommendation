"""Re-run ``books.categorize`` over the books already in the database (no data is wiped).

    python manage.py recategorize_books                    # dry run: summary of old -> new
    python manage.py recategorize_books --apply            # write the changes
    python manage.py recategorize_books --source fixtures/master_data.json --apply

Uses the same ``categorize`` call as ``import_books``. The database keeps no Aladin path and no
original label, so by default each book's *current* category is fed back in as the source
label; ``categorize`` is a fixpoint, so this gives the import result and re-runs change nothing.
``--source`` (an ``import_books``/``fetch_aladin`` JSON) supplies the original label and the
Aladin ``categoryName`` by ISBN instead, which keeps books that had an Aladin path exactly as
the path says. Only ``Book.category`` is updated; shelves, ratings, threads etc. are untouched.

Output is ASCII-only (category slugs, counts) so it is safe on any console encoding.
Afterwards run ``embed_books`` so the vector index picks up the new categories.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from books.categorize import CATEGORIES, categorize
from books.cleaning import clean_text, normalize_isbn13
from books.models import Book, Category

UPDATE_BATCH = 500  # ids per UPDATE ... WHERE id IN (...), well under SQLite's variable limit


def _label(category: Category) -> str:
    slug = category.slug or ""
    return slug if slug.isascii() and slug else f"category#{category.pk}"


def load_source(path: Path) -> dict[str, tuple[str | None, str | None]]:
    """``isbn13 -> (source category name, Aladin categoryName)`` from an import JSON."""
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CommandError(f"cannot read source JSON: {exc}") from exc
    if not isinstance(records, list):
        raise CommandError("source must be a Django-fixture style JSON array")
    names = {
        r.get("pk"): clean_text((r.get("fields") or {}).get("name"), 50)
        for r in records
        if str(r.get("model", "")).lower() == "books.category"
    }
    source: dict[str, tuple[str | None, str | None]] = {}
    for record in records:
        if str(record.get("model", "")).lower() != "books.book":
            continue
        fields = record.get("fields") or {}
        isbn = normalize_isbn13(fields.get("isbn13"))
        if isbn and isbn not in source:  # first occurrence wins, like import_books
            aladin = fields.get("aladin_category") or fields.get("categoryName")
            source[isbn] = (names.get(fields.get("category")) or None, aladin or None)
    return source


class Command(BaseCommand):
    help = "Re-categorize existing books with books.categorize (dry run unless --apply)."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="write the changes")
        parser.add_argument(
            "--source",
            default="",
            help="import JSON whose original labels / Aladin paths are used (matched by isbn13)",
        )

    def handle(self, *args, **options):
        source = {}
        if options["source"]:
            path = Path(options["source"])
            if not path.is_absolute() and not path.exists():
                path = Path(settings.BASE_DIR) / path
            if not path.exists():
                raise CommandError(f"source not found: {path}")
            source = load_source(path)

        existing = {category.name: category for category in Category.objects.all()}
        by_id = {category.pk: category for category in existing.values()}
        definitions = {definition.name: definition for definition in CATEGORIES}
        transitions: Counter = Counter()
        targets: dict[str, list[int]] = defaultdict(list)
        scanned = 0

        books = Book.objects.only(
            "id", "isbn13", "title", "publisher", "description", "category_id"
        ).order_by("id")
        for book in books.iterator(chunk_size=2000):
            scanned += 1
            old = by_id[book.category_id]
            label, aladin = source.get(book.isbn13, (None, None))
            name = categorize(
                book.title,
                book.publisher,
                current=label or old.name,
                aladin_category=aladin,
                description=book.description,
            )
            if name == old.name:
                continue
            if name in existing:
                new_label = _label(existing[name])
            elif name in definitions:  # created on --apply
                new_label = definitions[name].slug
            else:
                continue
            transitions[(_label(old), new_label)] += 1
            targets[name].append(book.pk)

        changed = sum(transitions.values())
        mode = "apply" if options["apply"] else "dry-run"
        self.stdout.write(f"[{mode}] scanned {scanned} books, {changed} change category")
        for (old_label, new_label), count in sorted(transitions.items(), key=lambda t: -t[1]):
            self.stdout.write(f"  {old_label} -> {new_label}: {count}")

        if not options["apply"]:
            if changed:
                self.stdout.write("dry run: nothing written (use --apply)")
            return

        updated = 0
        with transaction.atomic():
            for name, ids in targets.items():
                category = existing.get(name) or self._create_category(definitions[name])
                for start in range(0, len(ids), UPDATE_BATCH):
                    batch = ids[start : start + UPDATE_BATCH]
                    updated += Book.objects.filter(pk__in=batch).update(category=category)
        self.stdout.write(self.style.SUCCESS(f"updated {updated} books"))
        if updated:
            self.stdout.write("next: run embed_books so the vector index sees the new categories")

    @staticmethod
    def _create_category(definition) -> Category:
        category, _ = Category.objects.get_or_create(
            name=definition.name, defaults={"slug": definition.slug, "order": definition.order}
        )
        return category
