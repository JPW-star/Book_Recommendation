"""Serializer fields for database ids coming from clients (query strings and JSON bodies).

Primary keys are 64-bit (``BigAutoField``). A value outside ``1..MAX_DB_ID`` can never match
a row, and some lookups (e.g. a ``ForeignKey`` filter such as ``book_id=``) crash with
``OverflowError`` on SQLite instead of matching nothing, so ids are range-checked before any
query runs and a bad value is a 400 ``validation_error``.
"""

from rest_framework import serializers

#: largest signed 64-bit integer (BIGINT / ``BigAutoField``)
MAX_DB_ID = 2**63 - 1

_ID_ERRORS = {
    "invalid": "올바른 id(숫자)를 입력해 주세요.",
    "min_value": "올바른 id가 아닙니다.",
    "max_value": "올바른 id가 아닙니다.",
    "max_string_length": "올바른 id가 아닙니다.",
}


def IdField(**kwargs) -> serializers.IntegerField:
    """``IntegerField`` bounded to ``1..MAX_DB_ID`` (any extra kwargs pass through)."""
    error_messages = {**_ID_ERRORS, **kwargs.pop("error_messages", {})}
    return serializers.IntegerField(
        min_value=1, max_value=MAX_DB_ID, error_messages=error_messages, **kwargs
    )


class IdRelatedField(serializers.PrimaryKeyRelatedField):
    """``PrimaryKeyRelatedField`` that answers ``does_not_exist`` for out-of-range ids
    without querying the database."""

    def to_internal_value(self, data):
        if isinstance(data, bool):
            self.fail("incorrect_type", data_type=type(data).__name__)
        candidate = data
        if isinstance(data, str) and data.strip().isdigit():
            candidate = int(data.strip())
        if isinstance(candidate, int) and not 1 <= candidate <= MAX_DB_ID:
            self.fail("does_not_exist", pk_value=data)
        return super().to_internal_value(data)
