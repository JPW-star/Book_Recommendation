r"""Pure, side-effect-free book categorization rules used by ``import_books`` / ``fetch_aladin``.

The source data (Aladin) was categorized with substring checks such as ``"시" in name`` which
sent every "시험" (exam) book to 시/에세이, and left most manga under 소설. ``categorize``
re-derives the category from title/publisher signals and only falls back to the source
category when no rule fires.

Rules (in priority order):
1. goods (jigsaw puzzles, goods box/kit/package, "한정판 굿즈") are not books -> skipped.
2. comics: comic publishers/labels ("대원씨아이(만화)", "서울미디어코믹스", "- S코믹스" ...);
   light-novel labels ("L Novel", "S Novel+", "L Books") and "(단행본)" imprints excluded.
   A bare volume pattern (``\d+권$``, "1~6 세트 - 전6권") is NOT enough on its own: novel and
   exam box sets use it too.
3. exam prep: strong keywords in the main title, weak ones ("시험", "합격", "공무원") only
   with exam context, or exam-only publishers.
4. otherwise the Aladin category path (segment-exact) or the existing category.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class CategoryDef:
    name: str
    slug: str
    order: int


NOVEL = "소설"
POEM_ESSAY = "시/에세이"
ECONOMY = "경제/경영"
SELF_HELP = "자기계발"
HUMANITIES = "인문/사회/역사"
SCIENCE_IT = "과학/IT"
KIDS = "어린이/청소년"
COMICS = "만화/웹툰"
EXAM = "수험서/자격증"
ETC = "기타"

CATEGORIES: tuple[CategoryDef, ...] = (
    CategoryDef(NOVEL, "novel", 1),
    CategoryDef(POEM_ESSAY, "poem-essay", 2),
    CategoryDef(ECONOMY, "economy-business", 3),
    CategoryDef(SELF_HELP, "self-help", 4),
    CategoryDef(HUMANITIES, "humanities", 5),
    CategoryDef(SCIENCE_IT, "science-it", 6),
    CategoryDef(KIDS, "kids-teens", 7),
    CategoryDef(COMICS, "comics", 8),
    CategoryDef(EXAM, "exam", 9),
    CategoryDef(ETC, "etc", 10),
)
CATEGORY_NAMES = frozenset(c.name for c in CATEGORIES)

# ---------------------------------------------------------------------------
# goods (not books): skipped on import
# ---------------------------------------------------------------------------
_GOODS_RE = re.compile(
    r"직소\s*퍼즐"  # jigsaw puzzles
    r"|\d+\s*피스\b"  # "108피스"
    r"|퍼즐\s*에디션"  # "(한정판 퍼즐 에디션)"
    r"|굿즈\s*(?:박스|키트|패키지)"  # goods box / kit / package sets
    r"|굿즈\s*한정판|한정판\s*굿즈"  # "(아크릴 굿즈 한정판)"
)


def is_goods(title: str) -> bool:
    return bool(_GOODS_RE.search(title or ""))


# ---------------------------------------------------------------------------
# exam / certification (수험서/자격증)
# ---------------------------------------------------------------------------
# Matched against titles only (descriptions mention "시험" casually).
# NOTE: never match a bare "시" -- that was the old bug ("시험" -> 시/에세이).
_EXAM_STRONG_RE = re.compile(
    r"기출|자격증|자격검정|모의고사|문제집|기본서|임용"
    r"|토익|TOEIC|토플|TOEFL|텝스|TEPS|오픽|OPIc|JLPT|HSK|JPT"
    r"|한국사\s*능력\s*검정|한능검|공인중개사|컴퓨터\s*활용\s*능력|컴활"
    r"|정보처리\s*(?:기사|기능사|산업기사)|기능사|산업기사|(?:전기|건축|토목|소방설비)\s*기사"
    r"|기사\s*(?:필기|실기|필답형)"
    r"|SQLD|ADsP|빅데이터\s*분석\s*기사|NCS|PSAT|LEET|GSAT|인적성"
    r"|변호사\s*시험|법원직|검찰직|경찰\s*(?:공무원|간부|승진|채용|학개론)"
    r"|소방\s*(?:공무원|학개론|단기)|[579]급\s*(?:공무원|대비|시험|공채)",
    re.IGNORECASE,
)
# need a second exam-ish signal (study-method self-help books also say "시험", "합격")
_EXAM_WEAK_RE = re.compile(r"시험|공무원|수능|합격|직무수행능력")
_EXAM_CONTEXT_RE = re.compile(
    r"^\s*20\d\d\s|필기|실기|대비|개정|최신|핵심|한권으로|끝내기|문제|\d급|특강|완성"
)
# publishers / imprints that only publish exam prep
_EXAM_PUBLISHER_RE = re.compile(
    r"해커스|에듀윌|시대고시|박문각|메가공무원|에스티유니타스|공단기|윌비스|서울고시각|"
    r"챔프스터디|이패스코리아|법률저널"
)


def _split_title(title: str) -> tuple[str, str]:
    """Aladin titles are "main - subtitle"."""
    main, _, sub = (title or "").partition(" - ")
    return main, sub


def is_exam(title: str, publisher: str = "") -> bool:
    if _EXAM_PUBLISHER_RE.search(publisher or ""):
        return True
    main, sub = _split_title(title)
    if _EXAM_STRONG_RE.search(main):
        return True
    main_weak = bool(_EXAM_WEAK_RE.search(main))
    if main_weak and (_EXAM_CONTEXT_RE.search(title) or _EXAM_STRONG_RE.search(sub)):
        return True
    # a strong signal only in the subtitle needs some exam context as well
    return bool(_EXAM_STRONG_RE.search(sub) and _EXAM_CONTEXT_RE.search(title))


# ---------------------------------------------------------------------------
# comics / webtoon (만화/웹툰)
# ---------------------------------------------------------------------------
_COMIC_PUBLISHER_RE = re.compile(
    r"\(만화\)|\(웹툰\)"  # "대원씨아이(만화)", "미스터블루(웹툰)"
    r"|대원씨아이|학산문화사|서울미디어코믹스|디앤씨웹툰|영상출판미디어"
    r"|디앤씨미디어|D&C미디어|D&C웹툰|루트미디어"
    r"|코믹스|COMICS|코믹|웹툰|애니북스|재담|YNK\s*MEDIA|영컴|YOUNG\s*COM"
    r"|캐롯툰|파인툰|레진|투믹스|블랙디|blackD",
    re.IGNORECASE,
)
# general-book / light-novel imprints of comic houses ("학산문화사(단행본)")
_NOT_COMIC_PUBLISHER_RE = re.compile(r"\(단행본\)|노벨|Novel", re.IGNORECASE)
# label/imprint markers inside titles ("- S코믹스", "SL Comic", "- 만화", "만화 OOO 3")
_COMIC_TITLE_RE = re.compile(
    r"[SLJ]\s*코믹스|노엔\s*코믹스|루비\s*코믹스|코믹\s*라르고|\bS?L\s*Comic\b|\bComic\s*[LJ]\b"
    r"|(?:^|\s)-\s*만화(?:\s|,|$)|^만화\s"
)
# light novels / essays from comic publishers are not comics
_NOT_COMIC_TITLE_RE = re.compile(r"Novel|노벨|소설|에세이|대본집|\bL\s*Books?\b", re.IGNORECASE)


def is_comic_publisher(publisher: str) -> bool:
    publisher = publisher or ""
    return bool(
        _COMIC_PUBLISHER_RE.search(publisher) and not _NOT_COMIC_PUBLISHER_RE.search(publisher)
    )


def is_comic(title: str, publisher: str = "") -> bool:
    title = title or ""
    if _NOT_COMIC_TITLE_RE.search(title):
        return False
    return bool(_COMIC_TITLE_RE.search(title)) or is_comic_publisher(publisher)


# ---------------------------------------------------------------------------
# Aladin categoryName ("국내도서>소설/시/희곡>한국시") -> our category
# ---------------------------------------------------------------------------
_ALADIN_TOP_LEVEL = {
    "소설/시/희곡": NOVEL,
    "장르소설": NOVEL,
    "에세이": POEM_ESSAY,
    "경제경영": ECONOMY,
    "자기계발": SELF_HELP,
    "인문학": HUMANITIES,
    "사회과학": HUMANITIES,
    "역사": HUMANITIES,
    "종교/역학": HUMANITIES,
    "예술/대중문화": HUMANITIES,
    "과학": SCIENCE_IT,
    "컴퓨터/모바일": SCIENCE_IT,
    "어린이": KIDS,
    "유아": KIDS,
    "청소년": KIDS,
    "초등학교참고서": KIDS,
    "만화": COMICS,
    "수험서/자격증": EXAM,
    "외국어": EXAM,
    "중학교참고서": EXAM,
    "고등학교참고서": EXAM,
}
_POETRY_SEGMENTS = {"한국시", "외국시", "시", "시조", "동시"}


def category_from_aladin(category_name: str | None) -> str | None:
    """Map an Aladin ``categoryName`` path onto one of our category names (segment-exact)."""
    if not category_name:
        return None
    segments = [s.strip() for s in category_name.split(">") if s.strip()]
    if len(segments) < 2:
        return None
    top = segments[1]
    if top == "소설/시/희곡" and any(s in _POETRY_SEGMENTS for s in segments[2:]):
        return POEM_ESSAY
    return _ALADIN_TOP_LEVEL.get(top, ETC)


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def categorize(
    title: str,
    publisher: str = "",
    current: str | None = None,
    aladin_category: str | None = None,
) -> str:
    """Return the category name for a book.

    Priority: comic publisher/label > exam keywords > Aladin path > ``current`` > 기타.
    Comics go first because manga titles often contain exam words ("3차 시험", "공무원").
    Kids' books keep their category unless a comic *publisher* (not a title marker) says so.
    """
    base = category_from_aladin(aladin_category) or (current if current in CATEGORY_NAMES else None)
    if is_comic(title, publisher):
        if base == KIDS and not is_comic_publisher(publisher):
            return KIDS
        return COMICS
    if is_exam(title, publisher):
        return EXAM
    return base or ETC
