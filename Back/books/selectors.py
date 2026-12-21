"""Book query helpers shared across apps (books, threads, recommendations, accounts).

Stable contract for wave 2 — other apps import these; extend, don't rename:

- ``with_book_stats(qs=None)`` → Book queryset annotated with
  ``rating_avg`` (float|None), ``rating_count``, ``threads_count`` (visible threads),
  ``shelf_count`` and ``popularity`` (threads*3 + shelf + ratings*2), with ``category`` joined.
  Uses correlated subqueries, so the number of SQL queries does not grow with the list length.
"""

from django.db.models import Avg, F, FloatField, OuterRef, Subquery

from core.db import SubqueryCount
from threads.models import Thread

from .models import Book, ShelfEntry


def with_book_stats(qs=None):
    qs = Book.objects.all() if qs is None else qs
    rated = ShelfEntry.objects.filter(book=OuterRef("pk"), rating__isnull=False)
    rating_avg = Subquery(
        rated.order_by().values("book").annotate(avg=Avg("rating")).values("avg")[:1],
        output_field=FloatField(),
    )
    return (
        qs.select_related("category")
        .annotate(
            rating_avg=rating_avg,
            rating_count=SubqueryCount(rated),
            threads_count=SubqueryCount(
                Thread.objects.filter(book=OuterRef("pk"), is_hidden=False)
            ),
            shelf_count=SubqueryCount(ShelfEntry.objects.filter(book=OuterRef("pk"))),
        )
        .annotate(popularity=F("threads_count") * 3 + F("shelf_count") + F("rating_count") * 2)
    )
