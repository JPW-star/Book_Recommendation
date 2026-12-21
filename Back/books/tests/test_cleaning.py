from datetime import date

import pytest

from books.cleaning import (
    clamp_review_rank,
    clean_text,
    normalize_isbn13,
    parse_pubdate,
    upscale_cover,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (
            "http://image.aladin.co.kr/product/123/45/coversum/k1234_1.jpg",
            "https://image.aladin.co.kr/product/123/45/cover500/k1234_1.jpg",
        ),
        (
            "https://image.aladin.co.kr/product/123/45/cover/k1234_1.jpg",
            "https://image.aladin.co.kr/product/123/45/cover500/k1234_1.jpg",
        ),
        (
            "https://image.aladin.co.kr/product/123/45/cover200/k1234_1.jpg",
            "https://image.aladin.co.kr/product/123/45/cover500/k1234_1.jpg",
        ),
        (
            "https://image.aladin.co.kr/product/123/45/cover500/k1234_1.jpg",
            "https://image.aladin.co.kr/product/123/45/cover500/k1234_1.jpg",
        ),
        ("https://example.com/cover/x.jpg", "https://example.com/cover/x.jpg"),
        ("", ""),
        (None, ""),
    ],
)
def test_upscale_cover(raw, expected):
    assert upscale_cover(raw) == expected


def test_upscale_cover_drops_overlong_urls():
    assert upscale_cover("https://example.com/" + "a" * 600) == ""


def test_clean_text_unescapes_and_truncates():
    assert clean_text("&lt;괴수 8호&gt;  16권\n 특전판") == "<괴수 8호> 16권 특전판"
    assert clean_text("&#8231;") == "‧"
    assert clean_text("가" * 10, 5) == "가가가가…"
    assert clean_text(None) == ""


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("9788901246086", "9788901246086"),
        (" 978-89-01246-08-6 ", "9788901246086"),
        ("S000832736970", None),
        ("123", None),
        (None, None),
    ],
)
def test_normalize_isbn13(raw, expected):
    assert normalize_isbn13(raw) == expected


def test_parse_pubdate():
    assert parse_pubdate("2020-10-16") == date(2020, 10, 16)
    assert parse_pubdate("2020-10-16T00:00:00") == date(2020, 10, 16)
    assert parse_pubdate("") is None
    assert parse_pubdate("not a date") is None


@pytest.mark.parametrize(("raw", "expected"), [(9, 9), ("10", 10), (11, 10), (-1, 0), (None, 0)])
def test_clamp_review_rank(raw, expected):
    assert clamp_review_rank(raw) == expected
