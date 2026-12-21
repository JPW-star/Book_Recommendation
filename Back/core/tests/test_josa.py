import pytest

from core.utils import josa


@pytest.mark.parametrize(
    ("word", "particle", "expected"),
    [
        ("스레드", "을/를", "스레드를"),
        ("댓글", "을/를", "댓글을"),
        ("댓글", "이/가", "댓글이"),
        ("글", "이/가", "글이"),
        ("코스모스", "은/는", "코스모스는"),
        ("1페이지 철학 365", "은/는", "1페이지 철학 365는"),
        ("해리 포터 1", "을/를", "해리 포터 1을"),
        ("책", "과/와", "책과"),
        ("'새싹'", "으로/로", "'새싹'으로"),
        ("'나무'", "으로/로", "'나무'로"),
        ("서울", "으로/로", "서울로"),
        ("소년이 온다 (특별판)", "을/를", "소년이 온다 (특별판)을"),
        ("Python", "을/를", "Python을"),
        ("Vue", "을/를", "Vue를"),
        ("★", "을/를", "★을(를)"),
        ("★", "으로/로", "★(으)로"),
        ("", "이/가", "이(가)"),
    ],
)
def test_josa(word, particle, expected):
    assert josa(word, particle) == expected


def test_josa_rejects_unknown_particle():
    with pytest.raises(ValueError, match="unsupported particle"):
        josa("책", "의/의")
