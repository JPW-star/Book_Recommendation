"""Pure helpers that normalize raw Aladin fields before they hit the database."""

import html
import re
from datetime import date

from core.utils import collapse_whitespace, truncate

_ALADIN_HOST_RE = re.compile(r"^http://image\.aladin\.co\.kr/", re.IGNORECASE)
# .../product/12345/67/coversum/xxxx.jpg -> .../cover500/xxxx.jpg
_ALADIN_COVER_SIZE_RE = re.compile(
    r"^(https://image\.aladin\.co\.kr/product/\d+/\d+/)"
    r"(?:coversum|cover|cover150|cover200|cover300|covermini)/",
    re.IGNORECASE,
)
_ISBN13_RE = re.compile(r"^\d{13}$")


def clean_text(value, limit: int | None = None) -> str:
    """Unescape HTML entities (``&lt;``), collapse whitespace and optionally truncate."""
    if value is None:
        return ""
    text = collapse_whitespace(html.unescape(str(value)))
    if limit is not None:
        text = truncate(text, limit)
    return text


def upscale_cover(url: str | None, max_length: int = 500) -> str:
    """Use the 500px Aladin cover (and https) when the URL is an Aladin size path."""
    if not url:
        return ""
    url = _ALADIN_HOST_RE.sub("https://image.aladin.co.kr/", url.strip())
    url = _ALADIN_COVER_SIZE_RE.sub(r"\1cover500/", url)
    return url if len(url) <= max_length else ""


def normalize_isbn13(value) -> str | None:
    if value is None:
        return None
    isbn = re.sub(r"[\s-]", "", str(value))
    return isbn if _ISBN13_RE.match(isbn) else None


def parse_pubdate(value) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        return None


def clamp_review_rank(value) -> int:
    try:
        rank = int(value)
    except (TypeError, ValueError):
        return 0
    return max(0, min(rank, 10))
