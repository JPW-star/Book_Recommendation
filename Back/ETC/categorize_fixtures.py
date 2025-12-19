import json
import os

def categorize_books():
    file_path = 'fixtures/merged_bestsellers.json'
    if not os.path.exists(file_path):
        print("파일을 찾을 수 없습니다.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    categories = [
        {"pk": 1, "name": "소설"},
        {"pk": 2, "name": "시/에세이"},
        {"pk": 3, "name": "경제/경영"},
        {"pk": 4, "name": "자기계발"},
        {"pk": 5, "name": "인문/사회/역사"},
        {"pk": 6, "name": "과학/IT"},
        {"pk": 7, "name": "어린이/청소년"},
        {"pk": 8, "name": "만화/웹툰"},
        {"pk": 9, "name": "수험서/자격증"},
        {"pk": 10, "name": "기타"}
    ]

    # 더 풍부한 키워드 맵핑 (우선순위 고려)
    mapping = [
        (9, ["토익", "시험", "문제집", "기출", "수능", "한능검", "자격증", "합격", "ets", "해커스", "공무원", "기사", "기본서", "모의고사", "영단어", "어휘", "lc", "rc", "toeic", "jlpt", "hsk", "기능사", "산업기사", "해법", "수학의", "개념원리"]),
        (8, ["만화", "코믹스", "웹툰", "애니메이션", "봇치", "괴수", "단행본", "코믹", "나루토", "원피스", "스파이", "최애의"]),
        (7, ["어린이", "동화", "그림책", "아동", "흔한남매", "초등", "청소년", "만화동화", "학습만화", "학년", "중학생", "교과서", "모험", "전래", "명작", "에듀", "주니어", "키즈"]),
        (3, ["주식", "투자", "경영", "경제", "부자", "금리", "금융", "재테크", "부동산", "비즈니스", "마케팅", "창업", "ceo", "돈", "부", "자산", "시장", "트렌드", "나스닥", "코스피", "워런 버핏", "기업", "회계"]),
        (6, ["과학", "물리", "수학", "해킹", "코딩", "파이썬", "우주", "신경과학", "생물", "화학", "지구", "기술", "ai", "인공지능", "딥러닝", "알고리즘", "코딩테스트", "자바", "c언어", "it", "컴퓨터", "공학"]),
        (1, ["소설", "장편", "단편", "이야기", "픽션", "문학", "작가", "선집", "컬렉션", "라이트노벨", "미스터리", "추리", "sf", "판타지", "로맨스", "무협", "스릴러", "앤솔러지", "전집"]),
        (2, ["에세이", "산문", "시집", "수필", "마음", "위로", "기록", "일기", "편지", "포토에세이", "그림에세이", "명언", "잠언", "인생", "위안", "고민", "사랑"]),
        (4, ["습관", "성공", "대화법", "심리", "루틴", "정신", "동기부여", "인생", "태도", "공부법", "시간관리", "메모", "기록법", "독서법", "갓생", "성장", "마인드", "자존감", "처세", "화술"]),
        (5, ["역사", "철학", "인문", "사회", "통계", "니체", "괴테", "고전", "정치", "법", "지리", "문화", "예술", "심리학", "인류", "그리스", "로마", "전쟁", "민주주의", "자본주의", "페미니즘", "젠더", "사상", "종교"])
    ]

    new_data = []
    
    # 카테고리 모델 추가
    for cat in categories:
        new_data.append({
            "model": "books.category",
            "pk": cat["pk"],
            "fields": {"name": cat["name"]}
        })

    book_count = 0
    stats = {i: 0 for i in range(1, 11)}

    for item in data:
        if item['model'] == 'books.book':
            title = item['fields']['title']
            desc = item['fields'].get('description', '')
            text = (title + " " + desc).lower()
            
            assigned_id = 10 # 기본값: 기타
            for cat_id, keywords in mapping:
                # 키워드가 텍스트에 포함되어 있는지 확인
                if any(kw.lower() in text for kw in keywords):
                    assigned_id = cat_id
                    break
            
            item['fields']['category'] = assigned_id
            new_data.append(item)
            stats[assigned_id] += 1
            book_count += 1

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(new_data, f, ensure_ascii=False, indent=4)
    
    print(f"총 {book_count}권의 도서 더 정밀하게 분류 완료!")
    for cat in categories:
        print(f"- {cat['name']}: {stats[cat['pk']]}권")

if __name__ == "__main__":
    categorize_books()
