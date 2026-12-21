r"""Pure, side-effect-free book categorization rules used by ``import_books`` /
``fetch_aladin`` / ``recategorize_books``.

The source data (Aladin) was categorized with substring checks such as ``"시" in name`` which
sent every "시험" (exam) book to 시/에세이, and left most manga under 소설. It also filed most
poetry collections and a large share of non-fiction (philosophy, psychology, popular science,
essays) under 소설. ``categorize`` re-derives the category from title/publisher/description
signals and only falls back to the source category when no rule fires.

Rules (in priority order):
1. goods (jigsaw puzzles, goods box/kit/package, "한정판 굿즈") are not books -> skipped.
2. comics: comic publishers/labels ("대원씨아이(만화)", "서울미디어코믹스", "- S코믹스" ...);
   light-novel labels ("L Novel", "S Novel+", "L Books") and "(단행본)" imprints excluded.
   A bare volume pattern (``\d+권$``, "1~6 세트 - 전6권") is NOT enough on its own: novel and
   exam box sets use it too.
3. exam prep: strong keywords in the main title, weak ones ("시험", "합격", "공무원") only
   with exam context, or exam-only publishers.
4. a real Aladin category path (segment-exact) -> that category. Nothing below ever overrides it.
5. no Aladin path and a *low-trust* source label (소설, or none at all) -> the fallback rules
   (see "fallback rules" below): decisive poetry/comic markers first, then topic scoring of
   title (x3), publisher (+4) and description keywords against the evidence that the book
   is fiction. A topic wins only with a score >= ``MIN_TOPIC_SCORE`` that is strictly above
   the fiction score.
6. otherwise the source category, or 기타.

The function is a fixpoint: feeding its own output back in as ``current`` returns the same
category, so ``recategorize_books`` is idempotent.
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
# fallback rules: books WITHOUT an Aladin path whose source label is low-trust
# ---------------------------------------------------------------------------
# The source data put ~40% non-fiction under 소설 (sampled), so that label alone is not
# evidence of anything. A missing label (fetch_aladin item without a path) is treated alike.
# Every other source label was sampled as mostly right and is kept.
LOW_TRUST_LABELS = frozenset({NOVEL})

MIN_TOPIC_SCORE = 4
PUBLISHER_WEIGHT = 4

# Decisive markers: when one fires the category is settled without scoring.
# Poetry collections: "OOO 시집", "필사시집", "동시집", "시인선" (but not "시집가다/시집살이").
_POETRY_TITLE_RE = re.compile(
    r"시집(?!\s*(?:가|간|갈|살이|보내))|동시집|시조집|시선집|시인선|(?:^|\s)시\s*필사"
)
# Poetry series labels in descriptions: "창비시선 446권", "문학과지성 시인선 550권",
# "문학동네시인선 200", "민음의 시", "...의 세번째 시집", "첫 시집".
_POETRY_DESCRIPTION_RE = re.compile(
    r"시인선|창비\s*시선|실천\s*시선|민음의\s*시(?:\s|,|$)|세계\s*시인선"
    r"|(?:첫|번째|신작|유고|대표|첫번째)\s*시집|시집이다|시집을\s*(?:펴|출간|선보|묶)"
)
# ... unless the description clearly presents the book as prose fiction
# (a poet's first novel mentions the earlier poetry collection too).
_PROSE_FICTION_RE = re.compile(r"장편\s*소설|소설집|단편\s*소설|연작\s*소설|중편\s*소설")
# Comic labels in titles that the shared comic rules do not know (fallback only, so books
# with an Aladin path keep their previous assignment): 거북이북스 "RETRO PAN" manhwa label.
_FALLBACK_COMIC_TITLE_RE = re.compile(r"RETRO\s*PAN", re.IGNORECASE)

# Title keywords: (category, weight, regex); every DISTINCT word matched adds the weight, so
# "현실 편 : 역사 / 경제 / 정치 / 사회 / 윤리" is 4x humanities vs 1x economy. Non-fiction
# titles name their topic; novel titles are arbitrary, so only distinctive words belong here
# ("마음", "인생", "문명", "강의" all appear in novel titles: "나일 강의 죽음").
TITLE_KEYWORDS: tuple[tuple[str, int, str], ...] = (
    (
        NOVEL,
        9,
        r"소설(?!가)|Novel|노벨(?!상)|희곡|대본집|각본|시나리오|미스터리|스릴러|문학상|작품집"
        r"|앤솔러지|단편선|중단편",
    ),
    (POEM_ESSAY, 6, r"에세이|(?<!대)산문"),
    (
        HUMANITIES,
        4,
        r"철학|인문|심리|사회학|인류학|세계사|한국사|사상|교양|니체|쇼펜하우어|소크라테스|플라톤"
        r"|아리스토텔레스|논어|맹자|(?<!백만)장자|노자|도덕경|주역|마르크스|자본론|프로이트|아들러"
        r"|스토아|답사기|아트북|메이킹북|스토리보드|화보집|사진집",
    ),
    # generic topic words also found in novel titles ("사랑의 역사"): a novel blurb outweighs them
    (HUMANITIES, 3, r"역사|신화|정치|윤리|종교|미술|예술|건축|글쓰기|작법|병법"),
    (
        SCIENCE_IT,
        4,
        r"과학|우주론|물리|천문|진화|양자|수학|화학|생물|유전자|코딩|프로그래밍|인공지능"
        r"|\bAI\b|챗\s*GPT|데이터",
    ),
    (
        ECONOMY,
        4,
        r"경제|투자|주식(?!\s*회사)|부동산|재테크|경영|마케팅|비즈니스|\b부자|기업|브랜드|장사|창업"
        r"|ETF|금융|\b돈(?:\b|의|을|은|이|으로)",
    ),
    (
        SELF_HELP,
        4,
        r"자기\s*계발|습관|자존감|인간\s*관계|대화법|말투|말하기|공부법|리더십|멘탈|마인드|처세"
        r"|성공",
    ),
    (KIDS, 4, r"동화|그림책|어린이|초등"),
    (COMICS, 6, r"만화(?!경)|웹툰|코믹스|그래픽\s*노블"),
    (
        ETC,
        4,
        r"레시피|요리법|요리책|육아|다이어트|(?<!정신)건강(?!의학)|운동법|살림|인테리어|뜨개|컬러링",
    ),
    (ETC, 2, r"여행"),  # "걸리버 여행기", "시간 여행" -- needs another signal
)

# Description keywords: (category, weight, regex); each pattern counts once. NOVEL entries
# are the evidence for fiction that a topic has to beat. Keep them specific enough that a
# novel blurb does not trip them ("뇌과학", not "뇌", which also matches "고뇌").
DESCRIPTION_KEYWORDS: tuple[tuple[str, int, str], ...] = (
    # fiction evidence
    (
        NOVEL,
        4,
        r"장편\s*소설|소설집|단편\s*소설|연작\s*소설|중편\s*소설|소설\s*선집"
        r"|(?:과학|역사|추리|SF|판타지|공포|호러|연애|성장|청춘|가족|모험|범죄|심리|경찰|청소년)"
        r"\s*소설",
    ),
    (NOVEL, 4, r"소설(?!가)"),  # "소설가 OOO의 산문집" is not fiction evidence
    (
        NOVEL,
        3,
        r"세계\s*문학|문학\s*전집|고전\s*문학|Novel|노벨(?!상|문학상|평화상)|희곡|대본|각본"
        r"|시나리오",
    ),
    (NOVEL, 2, r"장편|미스터리|스릴러|추리|판타지|로맨스|\bSF\b|픽션"),
    (NOVEL, 2, r"문학상|나오키상|부커상|공쿠르상|아쿠타가와상|휴고상|네뷸러상|에드거상"),
    (NOVEL, 2, r"작중|밀실|형사|범인|용의자|죽은 채"),
    (NOVEL, 1, r"단편|주인공|등장인물|살인|탐정|기담|괴담|작품|서사"),
    # 시/에세이
    (
        POEM_ESSAY,
        5,
        r"산문집|에세이집|(?:첫|번째|신작)\s*(?:에세이|산문)|의\s*에세이|에세이(?:다|이다|\.|로서)"
        r"|산문선|에세이스트",
    ),
    # "대산문학상", "시집살이", "에세이 대회" -- plain mentions alone stay below MIN_TOPIC_SCORE
    (POEM_ESSAY, 3, r"에세이|(?<!대)산문|시집(?!\s*(?:가|간|갈|살이|보내))"),
    (POEM_ESSAY, 2, r"시인(?!선)|필사"),
    # 인문/사회/역사
    (HUMANITIES, 4, r"비평집|평론집|서평집|인문\s*교양|교양\s*인문"),
    (HUMANITIES, 3, r"철학(?!자)|인문학|사회학|심리학|정신분석|인류학|미학|작법"),
    (
        HUMANITIES,
        2,
        r"철학자|사상가|인문(?!학)|역사학|세계사|한국사|윤리학|정치학|교양서|정신\s*의학|트라우마"
        r"|니체|칸트|헤겔|쇼펜하우어|소크라테스|플라톤|아리스토텔레스|마르크스|프로이트|공자"
        r"|장자|아들러|스토아",
    ),
    (
        HUMANITIES,
        1,
        r"역사|정치|사회|윤리|사상|신화|종교|심리|민주주의|페미니즘|자본론|미술|예술|글쓰기"
        r"|사유|지성",
    ),
    # 과학/IT
    (
        SCIENCE_IT,
        3,
        r"과학자|뇌\s*과학|신경\s*과학|물리학|천문학|생물학|진화론|양자|우주론|인공지능|프로그래밍|법의학"
        r"|코딩",
    ),
    (
        SCIENCE_IT,
        2,
        r"(?<!뇌)(?<!신경)과학(?!자)|물리(?!학)|천문(?!학)|진화(?!론)|유전자|수학|의학|화학"
        r"|생물(?!학)|우주(?!론)",
    ),
    (SCIENCE_IT, 1, r"\bAI\b|데이터|기술|지구|기후|생태|자연"),
    # 경제/경영
    (ECONOMY, 3, r"경제학|투자|주식|부동산|재테크|마케팅|경영학|금융|창업"),
    (ECONOMY, 2, r"경제|경영|비즈니스|자본주의|기업|부자|CEO|브랜드"),
    (ECONOMY, 1, r"돈을|돈의|자본|시장"),
    # 자기계발
    (SELF_HELP, 3, r"자기\s*계발|자존감|인간관계|대화법|말투|처세|리더십|공부법|생산성|집중력"),
    (SELF_HELP, 2, r"습관|성공|말하기|동기부여|마인드|멘탈|상담"),
    (SELF_HELP, 1, r"조언|노하우|태도|목표|행복|위로"),
    # 어린이/청소년
    (KIDS, 3, r"그림책|동시집"),
    (KIDS, 1, r"어린이|동화|초등|유아"),
    # 만화/웹툰
    (COMICS, 4, r"그래픽\s*노블|교양\s*만화|만화책|순정\s*만화"),
    (COMICS, 3, r"만화(?!경|가)|코믹스"),
    (COMICS, 1, r"웹툰"),
    # 기타 (practical: cooking, travel, health, hobby, photo/art books)
    (ETC, 3, r"레시피|요리법|요리책|컬러링|살림|인테리어|뜨개"),
    (ETC, 2, r"육아|다이어트|여행기|건강|운동법|식단"),
)

# Publishers / imprints whose (non-comic, non-exam) list is essentially one topic.
PUBLISHER_TOPICS: tuple[tuple[str, str], ...] = (
    (SCIENCE_IT, r"사이언스북스|에이도스|동아시아|한빛미디어|위키북스|인사이트|길벗\s*IT"),
    (HUMANITIES, r"^통나무$|^그린비$|^도서출판\s*b$|^갈무리$|^난장$"),
)


def _compile(table):
    return tuple((category, weight, re.compile(pattern)) for category, weight, pattern in table)


_TITLE_KEYWORDS_RE = _compile(TITLE_KEYWORDS)
_DESCRIPTION_KEYWORDS_RE = _compile(DESCRIPTION_KEYWORDS)
_PUBLISHER_TOPICS_RE = tuple((category, re.compile(p)) for category, p in PUBLISHER_TOPICS)


def topic_scores(title: str, publisher: str = "", description: str = "") -> dict[str, int]:
    """Keyword score per category; NOVEL is the evidence that the book is fiction."""
    scores: dict[str, int] = dict.fromkeys(CATEGORY_NAMES, 0)
    for category, weight, pattern in _TITLE_KEYWORDS_RE:
        scores[category] += weight * len(set(pattern.findall(title or "")))
    for category, weight, pattern in _DESCRIPTION_KEYWORDS_RE:
        if pattern.search(description or ""):
            scores[category] += weight
    for category, pattern in _PUBLISHER_TOPICS_RE:
        if pattern.search(publisher or ""):
            scores[category] += PUBLISHER_WEIGHT
    return scores


def is_poetry_collection(title: str, description: str = "") -> bool:
    if _POETRY_TITLE_RE.search(title or ""):
        return True
    description = description or ""
    return bool(
        _POETRY_DESCRIPTION_RE.search(description) and not _PROSE_FICTION_RE.search(description)
    )


_CATEGORY_ORDER = {c.name: c.order for c in CATEGORIES}


def infer_low_trust(
    title: str, publisher: str = "", description: str = "", default: str = NOVEL
) -> str:
    """Category for a book whose only label is low-trust; ``default`` when nothing fires.

    1. decisive markers: comic label in the title, poetry collection (title or series label)
    2. the best-scoring topic, if it reaches ``MIN_TOPIC_SCORE`` and beats the fiction evidence
    3. fiction evidence alone (matters when there was no label at all)
    4. ``default``
    """
    if _FALLBACK_COMIC_TITLE_RE.search(title or ""):
        return COMICS
    if is_poetry_collection(title, description):
        return POEM_ESSAY
    scores = topic_scores(title, publisher, description)
    fiction = scores.pop(NOVEL)
    # ties go to the earlier category in CATEGORIES (stable, deterministic)
    best = max(scores, key=lambda name: (scores[name], -_CATEGORY_ORDER[name]))
    if scores[best] >= MIN_TOPIC_SCORE and scores[best] > fiction:
        return best
    if fiction >= MIN_TOPIC_SCORE:
        return NOVEL
    return default


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def categorize(
    title: str,
    publisher: str = "",
    current: str | None = None,
    aladin_category: str | None = None,
    *,
    description: str = "",
) -> str:
    """Return the category name for a book.

    Priority: comic publisher/label > exam keywords > Aladin path > fallback rules for a
    low-trust ``current`` > ``current`` > 기타.
    Comics go first because manga titles often contain exam words ("3차 시험", "공무원").
    Kids' books keep their category unless a comic *publisher* (not a title marker) says so.
    The fallback rules never run for a book with a usable Aladin path.
    """
    from_aladin = category_from_aladin(aladin_category)
    known = current if current in CATEGORY_NAMES else None
    base = from_aladin or known
    if is_comic(title, publisher):
        if base == KIDS and not is_comic_publisher(publisher):
            return KIDS
        return COMICS
    if is_exam(title, publisher):
        return EXAM
    if from_aladin is None and (known is None or known in LOW_TRUST_LABELS):
        return infer_low_trust(title, publisher, description, default=known or ETC)
    return base or ETC
