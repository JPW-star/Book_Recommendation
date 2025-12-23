
import os
import sys
import requests
import json
import time
from datetime import datetime
from dotenv import load_dotenv

# 환경 설정
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
load_dotenv(os.path.join(BASE_DIR, '.env'))

# TTB Key 가져오기
TTB_KEY = os.getenv("ALADIN_TTB_KEY", "")
if not TTB_KEY:
    try:
        with open(os.path.join(BASE_DIR, '.env'), 'r', encoding='utf-8') as f:
            for line in f:
                if "TTB_KEY" in line and "=" in line:
                    TTB_KEY = line.split('=')[1].strip().strip('"').strip("'")
                    break
    except:
        pass

if not TTB_KEY:
    print("❌ ALADIN_TTB_KEY not found in .env file.")
    sys.exit(1)

print(f"🔑 Using TTB Key: {TTB_KEY[:5]}***")

def get_category_pk(aladin_name):
    name = aladin_name if aladin_name else ""
    
    # 1. 소설
    if any(k in name for k in ["소설", "SF", "추리", "미스터리", "스릴러", "판타지", "로맨스", "드라마", "문학"]): return 1
    # 2. 시/에세이
    if any(k in name for k in ["시", "에세이", "수필", "시집", "편지", "기행", "글"]): return 2
    # 3. 경제/경영
    if any(k in name for k in ["경제", "경영", "마케팅", "비즈니스", "투자", "재테크", "금융", "부동산", "주식", "트렌드", "CEO", "리더십"]): return 3
    # 4. 자기계발
    if any(k in name for k in ["자기계발", "성공", "처세", "화술", "인간관계", "자기관리", "심리", "힐링"]): return 4
    # 5. 인문/사회/역사
    if any(k in name for k in ["인문", "사회", "역사", "철학", "교육", "정치", "문화", "예술", "종교", "교양", "신화", "사상"]): return 5
    # 6. 과학/IT
    if any(k in name for k in ["과학", "컴퓨터", "공학", "IT", "기술", "프로그래밍", "소프트웨어", "하드웨어", "모바일", "우주", "자연", "수학", "물리학", "화학", "생물학"]): return 6
    # 7. 어린이/청소년
    if any(k in name for k in ["어린이", "청소년", "유아", "아동", "동화", "그림책", "초등", "중등", "고등"]): return 7
    # 8. 만화/웹툰
    if any(k in name for k in ["만화", "웹툰", "코믹", "그래픽노블", "라이트노벨"]): return 8
    # 9. 수험서/자격증
    if any(k in name for k in ["수험서", "자격증", "학습", "참고서", "문제집", "토익", "토플", "어학", "외국어", "사전", "대학교재"]): return 9
    
    return 10 

def fetch_more_books():
    target_count = 10000
    file_path = os.path.join(BASE_DIR, 'fixtures', 'master_data.json')
    
    # 1. 기존 데이터 로드
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            final_data = json.load(f)
        print(f"📖 Loaded {len(final_data)} existing books.")
    else:
        print("❌ master_data.json not found. Run fetch_5years_bestsellers.py first.")
        return

    # 2. 기존 데이터 기반 초기화
    seen_isbns = set()
    max_pk = 0
    
    for item in final_data:
        isbn = item.get('fields', {}).get('isbn13')
        pk = item.get('pk')
        if isbn:
            seen_isbns.add(isbn)
        if pk and pk > max_pk:
            max_pk = pk
            
    current_pk = max_pk + 1
    total_unique = len(final_data)
    
    if total_unique >= target_count:
        print("✅ Already have enough books.")
        return

    print(f"🎯 Target: {target_count} books (Need {target_count - total_unique} more)")
    
    # 3. 2020년 12월부터 역순으로 수집
    year = 2020
    month = 12
    
    while total_unique < target_count:
        print(f"\n📅 Fetching: {year}년 {month}월")
        
        # 한 달에 최대 5페이지 수집
        for page in range(1, 6):
            if total_unique >= target_count:
                break
                
            url = "http://www.aladin.co.kr/ttb/api/ItemList.aspx"
            params = {
                'ttbkey': TTB_KEY,
                'QueryType': 'Bestseller',
                'MaxResults': 50,
                'start': page,
                'SearchTarget': 'Book',
                'output': 'js',
                'Version': '20131101',
                'Year': year,
                'Month': month,
                'Week': 3
            }
            
            try:
                res = requests.get(url, params=params)
                if res.status_code != 200:
                    print(f"   ❌ HTTP Error: {res.status_code}")
                    break
                    
                data = res.json()
                items = data.get('item', [])
                
                if not items:
                    print(f"   ⚠️ No items found for {year}/{month} Page {page}")
                    break
                    
                added_in_page = 0
                for item in items:
                    isbn = item.get('isbn13', '')
                    if not isbn or not item.get('title'):
                        continue
                        
                    if isbn in seen_isbns:
                        continue
                        
                    seen_isbns.add(isbn)
                    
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
                            "like_users": []
                        }
                    }
                    
                    final_data.append(book_entry)
                    current_pk += 1
                    added_in_page += 1
                    total_unique += 1
                    
                    if total_unique >= target_count:
                        break
                        
                print(f"   ✅ {year}/{month} Page {page}: Added {added_in_page} new books (Total: {total_unique})")
                
                if len(items) < 50:
                    break
                    
                time.sleep(0.1)
                
            except Exception as e:
                print(f"   ❌ Exception on {year}/{month} page {page}: {e}")
                time.sleep(1)
                break
        
        # 이전 달로 이동
        month -= 1
        if month == 0:
            month = 12
            year -= 1
            
        if year < 2010: # 안전장치 (너무 과거로 가지 않도록)
            print("⚠️ Reached year limit (2010). Stopping.")
            break

    # 4. 저장
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=4)
        
    print(f"\n🎉 Collection Complete!")
    print(f"📦 Total Unique Books: {len(final_data)}")
    print(f"💾 Updated: {file_path}")

if __name__ == "__main__":
    fetch_more_books()
