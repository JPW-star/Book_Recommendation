
import os
import sys
import requests
import json
import time
from dotenv import load_dotenv

# 환경 설정
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
load_dotenv(os.path.join(BASE_DIR, '.env'))

# TTB Key 가져오기
TTB_KEY = os.getenv("ALADIN_TTB_KEY", "")
if not TTB_KEY:
    # .env 파일 파싱
    try:
        with open(os.path.join(BASE_DIR, '.env'), 'r', encoding='utf-8') as f:
            for line in f:
                if "TTB_KEY" in line:
                    TTB_KEY = line.split('=')[1].strip()
                    break
    except:
        pass

print(f"🔑 Using TTB Key: {TTB_KEY}")

# 카테고리 정의 (고정)
CATEGORIES = [
    (1, "소설"), (2, "시/에세이"), (3, "경제/경영"), (4, "자기계발"),
    (5, "인문/사회/역사"), (6, "과학/IT"), (7, "어린이/청소년"),
    (8, "만화/웹툰"), (9, "수험서/자격증"), (10, "기타")
]

def get_category_pk(aladin_name):
    name = aladin_name
    if "소설" in name: return 1
    if "에세이" in name or "시" in name: return 2
    if "경제" in name or "경영" in name: return 3
    if "자기계발" in name: return 4
    if "인문" in name or "사회" in name or "역사" in name: return 5
    if "과학" in name or "컴퓨터" in name or "공학" in name: return 6
    if "어린이" in name or "청소년" in name or "유아" in name: return 7
    if "만화" in name: return 8
    if "수험서" in name or "자격증" in name or "학습" in name: return 9
    return 10 

def collect_master_books():
    # 0. 카테고리 데이터 먼저 생성
    final_data = []
    for pk, name in CATEGORIES:
        final_data.append({
            "model": "books.category",
            "pk": pk,
            "fields": {"name": name}
        })
        
    # 1. 수집 설정
    query_types = [
        "Bestseller", 
        "BlogBest", 
        "ItemEditorChoice", 
        "ItemNewSpecial"
    ]
    
    seen_isbns = set()
    current_pk = 1
    total_collected = 0
    
    # 2. 크롤링 시작
    print("🚀 Starting Master Book Collection (Target: 4,000+ raw items)...")
    
    for q_type in query_types:
        print(f"\n📂 Processing QueryType: {q_type}")
        
        # 1000권 = 50권 * 20페이지
        for page in range(1, 21):
            url = f"http://www.aladin.co.kr/ttb/api/ItemList.aspx?ttbkey={TTB_KEY}&QueryType={q_type}&MaxResults=50&start={page}&SearchTarget=Book&Output=js&Version=20131101"
            
            try:
                res = requests.get(url)
                data = res.json()
                items = data.get('item', [])
                
                if not items:
                    print(f"   ⚠️ Page {page}: No items returned. Stopping this query type.")
                    break
                    
                added_in_page = 0
                for item in items:
                    isbn = item.get('isbn13', '')
                    
                    # 필수 데이터 누락 체크
                    if not isbn or not item.get('title'):
                        continue
                        
                    # 중복 체크
                    if isbn in seen_isbns:
                        continue
                        
                    seen_isbns.add(isbn)
                    
                    # 데이터 매핑
                    book_entry = {
                        "model": "books.book",
                        "pk": current_pk,
                        "fields": {
                            "title": item.get('title', ''),
                            "author": item.get('author', ''),
                            "description": item.get('description', ''),
                            "isbn13": isbn,
                            "cover": item.get('cover', '').replace('coversum', 'cover500'),
                            "pubdate": item.get('pubDate', ''),
                            "publisher": item.get('publisher', ''),
                            "customerReviewRank": item.get('customerReviewRank', 0),
                            "subTitle": item.get('subTitle', ''),
                            "category": get_category_pk(item.get('categoryName', '')),
                            "like_users": [] # 관계 필드는 빈 리스트로 초기화
                        }
                    }
                    
                    final_data.append(book_entry)
                    current_pk += 1
                    added_in_page += 1
                    total_collected += 1
                
                print(f"   ✅ Page {page}: Added {added_in_page} new books (Total Unique: {total_collected})")
                
                # API 부하 방지
                time.sleep(0.2)
                
            except Exception as e:
                print(f"   ❌ Error on page {page}: {e}")
                time.sleep(1)

    # 3. 저장
    output_path = os.path.join(BASE_DIR, 'fixtures', 'master_data.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=4)
        
    print(f"\n🎉 Collection Complete!")
    print(f"📦 Total Books: {total_collected}")
    print(f"💾 Saved to: {output_path}")

if __name__ == "__main__":
    collect_master_books()
