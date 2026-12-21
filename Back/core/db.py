"""Query helpers shared by selectors."""

from django.db.models import IntegerField, Subquery


class SubqueryCount(Subquery):
    """``COUNT(*)`` of a correlated subquery, without GROUP BY / join fan-out.

    Usage::

        User.objects.annotate(
            followers_count=SubqueryCount(Follow.objects.filter(following=OuterRef("pk")))
        )
    """

    template = "(SELECT COUNT(*) FROM (%(subquery)s) _count)"
    output_field = IntegerField()

    def __init__(self, queryset, **extra):
        super().__init__(queryset.order_by().values("pk"), **extra)
