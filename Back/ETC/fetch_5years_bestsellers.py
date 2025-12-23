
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
    
    # 1. 소설: 소설, 장르소설 등
    if any(k in name for k in ["소설", "SF", "추리", "미스터리", "스릴러", "판타지", "로맨스", "드라마", "문학"]): return 1
    
    # 2. 시/에세이: 시, 에세이, 수필 등
    if any(k in name for k in ["시", "에세이", "수필", "시집", "편지", "기행", "글"]): return 2
    
    # 3. 경제/경영: 경제, 경영, 마케팅, 비즈니스, 투자, 재테크 등
    if any(k in name for k in ["경제", "경영", "마케팅", "비즈니스", "투자", "재테크", "금융", "부동산", "주식", "트렌드", "CEO", "리더십"]): return 3
    
    # 4. 자기계발: 자기계발, 처세, 화술, 인간관계 등
    if any(k in name for k in ["자기계발", "성공", "처세", "화술", "인간관계", "자기관리", "심리", "힐링"]): return 4
    
    # 5. 인문/사회/역사: 인문, 사회, 역사, 철학 등
    if any(k in name for k in ["인문", "사회", "역사", "철학", "교육", "정치", "문화", "예술", "종교", "교양", "신화", "사상"]): return 5
    
    # 6. 과학/IT: 과학, 컴퓨터, 공학 등
    if any(k in name for k in ["과학", "컴퓨터", "공학", "IT", "기술", "프로그래밍", "소프트웨어", "하드웨어", "모바일", "우주", "자연", "수학", "물리학", "화학", "생물학"]): return 6
    
    # 7. 어린이/청소년: 어린이, 청소년, 유아 등
    if any(k in name for k in ["어린이", "청소년", "유아", "아동", "동화", "그림책", "초등", "중등", "고등"]): return 7
    
    # 8. 만화/웹툰: 만화, 웹툰, 그래픽노블
    if any(k in name for k in ["만화", "웹툰", "코믹", "그래픽노블", "라이트노벨"]): return 8
    
    # 9. 수험서/자격증: 수험서, 자격증, 학습, 어학
    if any(k in name for k in ["수험서", "자격증", "학습", "참고서", "문제집", "토익", "토플", "어학", "외국어", "사전", "대학교재"]): return 9
    
    return 10 

def fetch_5years_bestsellers():
    target_count = 20000
    seen_isbns = set()
    final_data = []
    
    current_pk = 1
    total_unique = 0
    
    # 5년치 (현재로부터 과거 5년)
    end_year = datetime.now().year
    start_year = end_year - 4
    
    print(f"🚀 Starting 5-year Bestseller Collection ({start_year} - {end_year})")
    print(f"🎯 Target Unique Books: {target_count}")

    for year in range(start_year, end_year + 1):
        # 최신 데이터부터 가져오기 위해 월을 역순으로 돌릴 수도 있지만, 
        # 일단 연도/월 순서대로 진행합니다.
        for month in range(1, 13):
            # 현재 시간을 넘어가는 미래 데이터는 건너뛰기
            if year == end_year and month > datetime.now().month:
                break
                
            print(f"\n📅 Fetching: {year}년 {month}월")
            
            # 한 달에 최대 5페이지 수집 (페이지당 50권, 총 250권)
            # 5년 * 12개월 * 250권 = 약 15,000권 중 5,000권의 유니크한 책 확보 시도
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
                    'Week': 3  # 매월 셋째 주 데이터를 수집
                }
                
                try:
                    res = requests.get(url, params=params)
                    if res.status_code != 200:
                        print(f"   ❌ HTTP Error: {res.status_code}")
                        break
                        
                    data = res.json()
                    if 'errorMessage' in data:
                        print(f"   ❌ API Error: {data['errorMessage']}")
                        break
                        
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
            
            if total_unique >= target_count:
                break
        
        if total_unique >= target_count:
            break

    # 3. 저장
    output_path = os.path.join(BASE_DIR, 'fixtures', 'master_data.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=4)
        
    print(f"\n🎉 Collection Complete!")
    print(f"📦 Total Unique Books: {total_unique}")
    print(f"💾 Saved to: {output_path}")

if __name__ == "__main__":
    fetch_5years_bestsellers()
