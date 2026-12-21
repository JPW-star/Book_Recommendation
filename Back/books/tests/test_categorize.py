import pytest

from books import categorize as c


@pytest.mark.parametrize(
    ("title", "publisher", "current"),
    [
        ("원피스 105 - 루피의 꿈", "대원씨아이(만화)", c.NOVEL),
        ("주술회전 11 - 시부야 사변 -개문-", "서울미디어코믹스(서울문화사)", c.NOVEL),
        ("진격의 거인 32", "학산문화사(만화)", c.NOVEL),
        ("던전밥 10 - S코믹스", "㈜소미미디어", c.NOVEL),
        ("나 혼자만 레벨업 4 - 만화", "디앤씨웹툰비즈", c.NOVEL),
        ("만화 악역의 엔딩은 죽음뿐 1", "디앤씨웹툰비즈", c.NOVEL),
        ("고블린 슬레이어 10 - SL Comic", "디앤씨미디어(주)(D&C미디어)", c.NOVEL),
        ("백귀야행 28", "시공사(만화)", c.NOVEL),
        ("사카모토 데이즈 8 - 3차 시험", "대원씨아이(만화)", c.COMICS),  # not an exam book
        ("룩 백", "학산문화사(만화)", c.KIDS),
    ],
)
def test_comics(title, publisher, current):
    assert c.categorize(title, publisher, current=current) == c.COMICS


@pytest.mark.parametrize(
    ("title", "publisher"),
    [
        ("전생했더니 슬라임이었던 건에 대하여 21 - S Novel+", "㈜소미미디어"),
        ("고블린 슬레이어 13 - L Books", "디앤씨미디어(주)(D&C미디어)"),
        ("늑대와 향신료 23 - Extreme Novel", "학산문화사(라이트노벨)"),
        ("듄 신장판 1~6 세트 - 전6권", "황금가지"),  # `\d+권$` alone is not a comic signal
        ("나의 히어로 아카데미아 6 - 유에이 백서, 소설", "서울문화사"),
    ],
)
def test_novels_stay_novels(title, publisher):
    assert c.categorize(title, publisher, current=c.NOVEL) == c.NOVEL


def test_kids_comics_stay_kids_without_comic_publisher():
    title = "타키 포오 코믹 어드벤처 3 - 캐릭온TV 오리지널 코믹스"
    assert c.categorize(title, "대원키즈", current=c.KIDS) == c.KIDS
    assert c.categorize("멜로우 TV 1 - 인성 코믹북", "학산문화사(단행본)", current=c.KIDS) == c.KIDS


@pytest.mark.parametrize(
    ("title", "publisher", "current"),
    [
        ("2022 해커스 한국사 능력 검정시험 2주 합격 심화", "챔프스터디", c.POEM_ESSAY),
        ("큰별쌤 최태성의 별★별한국사 한국사능력검정시험 심화 상", "이투스북", c.POEM_ESSAY),
        ("2021 시나공 컴퓨터활용능력 1급 필기", "길벗", c.SCIENCE_IT),
        ("2022 선재국어 기본서 - 전4권", "에스티유니타스", c.NOVEL),
        ("해커스 토익 RC 리딩 READING", "해커스어학연구소", c.ETC),
        ("일반기계 기사 필답형 실기", "학진북스", c.SCIENCE_IT),
        ("민쌤의 각론과 교육과정 2 - 공립 유치원교사 임용시험 합격대비", "배움", c.POEM_ESSAY),
        ("2023 최신판 신한은행 SLT 필기시험", "시대고시기획", c.ECONOMY),
    ],
)
def test_exam_books(title, publisher, current):
    assert c.categorize(title, publisher, current=current) == c.EXAM


@pytest.mark.parametrize(
    ("title", "current"),
    [
        ("시와 산책", c.POEM_ESSAY),  # '시' must not trigger anything by itself
        ("시간의 흐름에 몸을 맡기다", c.POEM_ESSAY),
        ("모든 시험에 적용되는 33가지 진짜 공부법", c.SELF_HELP),
        ("슬기로운 공무원 생활 - 생각보다 방대하고 의외로 전문적인 공직 라이프", c.SELF_HELP),
        ("영어 공부 잘하는 아이는 이렇게 공부합니다 - 4년 만에 수능 모의고사 만점", c.HUMANITIES),
        ("초등 노트 필기의 기술", c.HUMANITIES),
        ("이게 되네? 챗GPT 미친 활용법 71제 - 전면 개정 2판", c.SCIENCE_IT),
        ("명탐정 코난 : 경찰학교 편 - 상", c.COMICS),
    ],
)
def test_no_false_exam_positives(title, current):
    assert c.categorize(title, "아무출판사", current=current) == current


@pytest.mark.parametrize(
    "title",
    [
        "BTS 액자 직소퍼즐 108피스 : 지민 - 퍼즐 1종 + 액자형 박스 + 포토 카드",
        "당연한 것들 (한정판 퍼즐 에디션)",
        "데뷔 못 하면 죽는 병 걸림 1부 초판 한정 굿즈박스 세트",
        "전지적 독자 시점 Part 2 & 3 : 굿즈키트 세트 - 전6권",
        "괴수 8호 16 (아크릴 굿즈 한정판)",
    ],
)
def test_goods(title):
    assert c.is_goods(title)


@pytest.mark.parametrize(
    "title",
    [
        "읽으면서 바로 써먹는 어린이 공포의 수학 퍼즐 1",
        "미니 캐릭터 그리는 법 - 작고 귀여운 굿즈 일러스트 그리기",
        "괴수 8호 4 (아크릴 디오라마 한정판)",
        "테라피스트",
    ],
)
def test_not_goods(title):
    assert not c.is_goods(title)


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("국내도서>소설/시/희곡>한국소설>2000년대 한국소설", c.NOVEL),
        ("국내도서>소설/시/희곡>한국시", c.POEM_ESSAY),
        ("국내도서>수험서/자격증>공무원 수험서>7/9급 공무원", c.EXAM),  # old bug: '시' -> 시/에세이
        ("국내도서>에세이>한국에세이", c.POEM_ESSAY),
        ("국내도서>만화>본격장르만화", c.COMICS),
        ("국내도서>컴퓨터/모바일>프로그래밍 언어", c.SCIENCE_IT),
        ("국내도서>요리/살림", c.ETC),
        ("국내도서", None),
        ("", None),
        (None, None),
    ],
)
def test_category_from_aladin(path, expected):
    assert c.category_from_aladin(path) == expected


def test_aladin_path_beats_current_category():
    assert (
        c.categorize(
            "어떤 시집",
            "문학과지성사",
            current=c.NOVEL,
            aladin_category="국내도서>소설/시/희곡>한국시",
        )
        == c.POEM_ESSAY
    )


def test_unknown_current_falls_back_to_etc():
    assert c.categorize("요리책", "출판사", current="없는 카테고리") == c.ETC
    assert c.categorize("요리책", "출판사") == c.ETC


def test_category_table():
    assert [d.name for d in c.CATEGORIES][:2] == [c.NOVEL, c.POEM_ESSAY]
    assert len({d.slug for d in c.CATEGORIES}) == len(c.CATEGORIES)


# ---------------------------------------------------------------------------
# fallback rules for low-trust source labels (no Aladin path)
# ---------------------------------------------------------------------------
# Books that the browser E2E found labelled 소설 (source data excerpts).
E2E_MISLABELLED = [
    pytest.param(
        "코스모스",
        "사이언스북스",
        "<콘택트>, <창백한 푸른 점> 등의 지은이 칼 세이건의 저작 중에서 가장 유명한 이 책은 "
        "우주, 별, 지구, 그리고 인간이 어우러져 빚어내는 매혹과 탐구의 역사를 매끄러운 글과 "
        "멋진 사진으로 담아내어, 출간 20년이 훌쩍 넘은 지금도 가장 읽을만한 교양서 중 하나로 "
        "자리매김하고 있다.",
        c.SCIENCE_IT,
        id="cosmos",
    ),
    pytest.param(
        "코스모스 - 가능한 세계들",
        "사이언스북스",
        "전설적인 과학 대서사 「코스모스」 시리즈의 최신작. 수식과 기호로 가려진 과학의 베일을 "
        "살짝 걷어 보면, 과학은 자연과 인간이 어우러져 만들어 내는 흥미진진한 이야기이다.",
        c.SCIENCE_IT,
        id="cosmos-possible-worlds",
    ),
    pytest.param(
        "지적 대화를 위한 넓고 얕은 지식 1 - 현실 편 : 역사 / 경제 / 정치 / 사회 / 윤리",
        "웨일북",
        "고대 이후부터 현대까지 우리에게 좀 더 가까운 시간의 지식들을 다룬 책이다. 현실 세계를 "
        "지배자와 피지배자로 구분해 어렵고 복잡한 지식들을 하나의 단순한 구조로 재편한다.",
        c.HUMANITIES,
        id="jidaenoelt",
    ),
    pytest.param(
        "읽기만 하면 내 것이 되는 1페이지 철학 365",
        "비에이블",
        "그동안 잘 알고는 싶지만 어렵게 느껴졌던 철학도 날마다 1페이지씩 365개의 주요 철학 "
        "지식을 한 권으로 읽다 보면 좀 더 쉽고 재미있게 배울 수 있다.",
        c.HUMANITIES,
        id="philosophy-365",
    ),
    pytest.param(
        "아르미안의 네 딸들 레트로판 1~20 세트 - 전20권 - RETRO PAN",
        "거북이북스",
        "전설의 명작, 시대의 걸작! 그 시절 우리가 사랑했던 순정, 〈아르미안의 네 딸들〉을 35년 "
        "세월을 거슬러 복원한다.",
        c.COMICS,
        id="armian-retro-pan",
    ),
    pytest.param(
        "그런 사람 또 없습니다 - 원태연 필사시집",
        "북로그컴퍼니",
        "원태연 시인이 18년 만에 쓴 신작 시와 그의 대표 시를 묶은 필사시집이다.",
        c.POEM_ESSAY,
        id="poetry-copybook",
    ),
]


@pytest.mark.parametrize(("title", "publisher", "description", "expected"), E2E_MISLABELLED)
def test_e2e_books_labelled_novel_are_recategorized(title, publisher, description, expected):
    assert c.categorize(title, publisher, current=c.NOVEL, description=description) == expected


@pytest.mark.parametrize(("title", "publisher", "description", "expected"), E2E_MISLABELLED)
def test_categorize_is_a_fixpoint(title, publisher, description, expected):
    """Feeding the result back as ``current`` changes nothing (recategorize_books relies on it)."""
    first = c.categorize(title, publisher, current=c.NOVEL, description=description)
    assert c.categorize(title, publisher, current=first, description=description) == first


@pytest.mark.parametrize(
    ("title", "description", "expected"),
    [
        # decisive: poetry collection (title marker / series label in the description)
        ("윤동주 시집", "", c.POEM_ESSAY),
        ("도움받는 기분", "문학과지성 시인선 552권. 백은선의 세번째 시집.", c.POEM_ESSAY),
        ("나는 천사에게 말을 배웠지", "2021년 '창비시선'의 문을 여는 첫번째 시집", c.POEM_ESSAY),
        # a novelist's first novel that mentions the earlier poetry collection stays fiction
        ("어떤 장편", "첫 시집 이후 10년 만에 내놓은 첫 장편소설.", c.NOVEL),
        # title keywords (every distinct word counts)
        ("마흔에 읽는 쇼펜하우어 - 마음의 위기를 다스리는 철학 수업", "", c.HUMANITIES),
        ("김상욱의 양자 공부 - 완전히 새로운 현대 물리학 입문", "", c.SCIENCE_IT),
        ("주식투자 절대 원칙", "", c.ECONOMY),
        ("어른의 대화법 - 상처받지 않고 상처 주지 않는 소통의 기술", "", c.SELF_HELP),
        ("만화로 보는 일리아스 - 트로이의 노래", "", c.COMICS),
        ("묘사하는 마음 - 김혜리 영화 산문집", "", c.POEM_ESSAY),
        ("디즈니 겨울왕국 2 아트북", "", c.HUMANITIES),  # Aladin 예술/대중문화
        # description scoring
        (
            "당신이 옳다",
            "정혜신의 적정심리학. 심리학과 정신분석, 트라우마 치유에 관한 책.",
            c.HUMANITIES,
        ),
        ("나는 자주 죽고 싶었고", "심리학자가 쓴 첫 에세이. 산문집.", c.POEM_ESSAY),
    ],
)
def test_low_trust_rules(title, description, expected):
    assert c.categorize(title, "아무출판사", current=c.NOVEL, description=description) == expected


@pytest.mark.parametrize(
    ("title", "description"),
    [
        ("밝은 밤", "작가 최은영의 첫 장편소설."),
        ("잘못된 장소 잘못된 시간", "이야기는 10월 말의 어느 날 밤 시작된다."),  # nothing fires
        ("나일 강의 죽음 - 애거서 크리스티 재단 공식 완역본", ""),  # "강의" is not "lecture"
        ("백만장자를 위한 공짜 음식 1", "코리안 디아스포라 삼부작의 첫 번째 소설."),  # not 장자
        ("달콤한 복수 주식회사", ""),  # 주식회사 is not 주식
        ("요리코를 위해", ""),
        ("사랑의 역사", "니콜 크라우스의 장편소설. 역사와 사랑에 관한 이야기."),
        ("레슨 인 케미스트리 1", "여성 과학자가 거의 없던 시대를 배경으로 한 이 소설은"),
        ("로기완을 만났다", "대산문학상, 이효석문학상 등 주요 문학상을 거머쥔 작가"),
        ("청과 부동명왕", "심한 시집살이에 소처럼 부려먹히다 도망친 여자."),
        ("도시와 그 불확실한 벽", "고교생 에세이 대회에서 만나 서로 좋아하게 된 그들은"),
        ("이상한 변호사 우영우 1 - 문지원 대본집", "드라마 대본집이다."),
        ("흔해빠진 직업으로 세계최강 10 - L Novel", ""),
    ],
)
def test_fiction_stays_novel(title, description):
    assert c.categorize(title, "아무출판사", current=c.NOVEL, description=description) == c.NOVEL


def test_publisher_table_is_a_topic_signal():
    assert c.categorize("욕망의 진화", "사이언스북스", current=c.NOVEL) == c.SCIENCE_IT
    # ... but fiction evidence still wins
    assert (
        c.categorize("어떤 SF", "사이언스북스", current=c.NOVEL, description="SF 장편소설")
        == c.NOVEL
    )


@pytest.mark.parametrize("current", [c.HUMANITIES, c.ECONOMY, c.KIDS, c.POEM_ESSAY, c.ETC])
def test_trusted_labels_are_kept(current):
    """Only the low-trust 소설 label is re-examined; descriptions never move other labels."""
    description = "칼 세이건의 우주 과학 교양서. 철학자의 시집."
    assert c.categorize("코스모스", "사이언스북스", current=current, description=description) == (
        current
    )


def test_missing_label_uses_fallback_rules():
    assert c.categorize("어떤 책", "출판사", current=None, description="장편소설") == c.NOVEL
    assert c.categorize("철학 수업", "출판사", current=None) == c.HUMANITIES
    assert c.categorize("어떤 책", "출판사", current=None) == c.ETC


ALADIN_PATHS = [
    ("국내도서>소설/시/희곡>한국소설>2000년대 한국소설", c.NOVEL),
    ("국내도서>소설/시/희곡>한국시", c.POEM_ESSAY),
    ("국내도서>과학>천문학>천문학 일반", c.SCIENCE_IT),
    ("국내도서>인문학>철학 일반", c.HUMANITIES),
    ("국내도서>요리/살림", c.ETC),
]


@pytest.mark.parametrize(("path", "expected"), ALADIN_PATHS)
@pytest.mark.parametrize(("title", "publisher", "description", "_"), E2E_MISLABELLED)
def test_aladin_path_books_unaffected_by_fallback_rules(
    path, expected, title, publisher, description, _
):
    """A real Aladin path wins over every fallback signal (title, publisher, description)."""
    if c.is_comic(title, publisher) or c.is_exam(title, publisher):
        pytest.skip("comic/exam overrides apply to path books too (unchanged behaviour)")
    for current in (c.NOVEL, c.ECONOMY, None):
        got = c.categorize(
            title, publisher, current=current, aladin_category=path, description=description
        )
        assert got == expected
        assert got == c.categorize(title, publisher, current=current, aladin_category=path)


def test_topic_scores_explain_a_decision():
    scores = c.topic_scores(
        "지적 대화를 위한 넓고 얕은 지식 1 - 현실 편 : 역사 / 경제 / 정치 / 사회 / 윤리"
    )
    assert scores[c.HUMANITIES] > scores[c.ECONOMY] > 0
    assert scores[c.NOVEL] == 0
