"""Small, dependency-free helpers."""

import re

_WHITESPACE_RE = re.compile(r"\s+")


def collapse_whitespace(text: str | None) -> str:
    """Trim and collapse runs of whitespace (including newlines) into single spaces."""
    if not text:
        return ""
    return _WHITESPACE_RE.sub(" ", text).strip()


def truncate(text: str | None, limit: int, suffix: str = "…") -> str:
    """Cut ``text`` to at most ``limit`` characters, ending with ``suffix`` when cut."""
    if not text:
        return ""
    if limit <= 0:
        return ""
    if len(text) <= limit:
        return text
    if limit <= len(suffix):
        return text[:limit]
    return text[: limit - len(suffix)].rstrip() + suffix


_TRUE_VALUES = {"1", "true", "yes", "on"}


def parse_bool(value: str | None, default: bool = False) -> bool:
    """Parse a query-string boolean (``?unread=true``)."""
    if value is None:
        return default
    return value.strip().lower() in _TRUE_VALUES


def parse_int(value, default: int | None = None) -> int | None:
    """Parse an int from a query param; returns ``default`` on missing/invalid input."""
    if value is None or value == "":
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
