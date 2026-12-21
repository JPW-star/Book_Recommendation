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
