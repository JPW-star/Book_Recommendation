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


# --- Korean particles (port of Front/ssafy-book/src/utils/josa.js) -------------------------

_JOSA_PAIRS = {
    "을/를": ("을", "를"),
    "이/가": ("이", "가"),
    "은/는": ("은", "는"),
    "과/와": ("과", "와"),
    "으로/로": ("으로", "로"),
}
_HANGUL_START, _HANGUL_END, _RIEUL = 0xAC00, 0xD7A3, 8
# Final consonant when the last digit is read aloud: 0 영, 1 일, 3 삼, 6 육, 7 칠, 8 팔.
_DIGIT_FINAL = {"0": "ㅇ", "1": "ㄹ", "3": "ㅁ", "6": "ㄱ", "7": "ㄹ", "8": "ㄹ"}
_TRAILING_PUNCT_RE = re.compile(r"[\s\"'”’)\]}>.,!?…·]+$")
_EN_RIEUL_RE = re.compile(r"[lr]$")
_EN_FINAL_RE = re.compile(r"(?:[mn]|ng|[bkp]|ck)$")


def _final_consonant(word: str) -> tuple[bool, bool] | None:
    """``(has_final, is_rieul)`` for the last meaningful character, or None if unknown."""
    text = _TRAILING_PUNCT_RE.sub("", (word or "").strip())
    if not text:
        return None
    ch = text[-1]
    code = ord(ch)
    if _HANGUL_START <= code <= _HANGUL_END:
        jong = (code - _HANGUL_START) % 28
        return jong != 0, jong == _RIEUL
    if ch.isdigit() and ch.isascii():
        final = _DIGIT_FINAL.get(ch)
        return final is not None, final == "ㄹ"
    if ch.isascii() and ch.isalpha():
        lower = text.lower()
        if _EN_RIEUL_RE.search(lower):
            return True, True
        return bool(_EN_FINAL_RE.search(lower)), False
    return None


def josa(word: str, particle: str) -> str:
    """Append the right Korean particle: ``josa("스레드", "을/를") == "스레드를"``.

    Supports 을/를, 이/가, 은/는, 과/와, 으로/로 ('로' after a vowel or ㄹ). When the last
    character can't be read (symbols, emoji), falls back to the bracketed form "을(를)".
    """
    try:
        with_final, without_final = _JOSA_PAIRS[particle]
    except KeyError:
        raise ValueError(f"unsupported particle: {particle}") from None
    text = str(word or "")
    info = _final_consonant(text)
    if info is None:
        return f"{text}(으)로" if with_final == "으로" else f"{text}{with_final}({without_final})"
    has_final, is_rieul = info
    if with_final == "으로":
        return f"{text}{'으로' if has_final and not is_rieul else '로'}"
    return f"{text}{with_final if has_final else without_final}"
