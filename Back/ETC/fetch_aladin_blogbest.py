
import os
import sys
import requests
import json
import django
from dotenv import load_dotenv

# 환경 설정
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
load_dotenv(os.path.join(BASE_DIR, '.env'))

# Django Setup
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "book_system.settings")
django.setup()

from books.models import Book

# TTB Key
TTB_KEY = os.getenv("ALADIN_TTB_KEY", "")
if not TTB_KEY:
    with open(os.path.join(BASE_DIR, '.env'), 'r', encoding='utf-8') as f:
        for line in f:
            if "TTB_KEY" in line:
                TTB_KEY = line.split('=')[1].strip()
                break

print(f"🔑 Use TTB Key: {TTB_KEY}")

def map_category(aladin_cat_name):
    name = aladin_cat_name
    if "소설" in name: return 1
    if "에세이" in name or "시" in name: return 2
    if "경제" in name or "경영" in name: return 3
    if "자기계발" in name: return 4
    if "인문" in name or "사회" in name or "역사" in name: return 5
    if "과학" in name or "컴퓨터" in name: return 6
    if "어린이" in name or "청소년" in name: return 7
    if "만화" in name: return 8
    if "수험서" in name or "자격증" in name: return 9
    return 10 

def fetch_books():
    # 1. 기존 DB의 ISBN 로드 (중복 방지)
    existing_isbns = set(Book.objects.values_list('isbn13', flat=True))
    print(f"📚 Existing books in DB: {len(existing_isbns)}")

    all_books = []
    current_pk = 2000 
    
    # 중복 감안해서 4페이지(200권) 정도 훑어서 채움
    for page in range(1, 5): 
        url = f"http://www.aladin.co.kr/ttb/api/ItemList.aspx?ttbkey={TTB_KEY}&QueryType=BlogBest&MaxResults=50&start={page}&SearchTarget=Book&Output=js&Version=20131101"
        
        print(f"📡 Fetching page {page}...")
        try:
            res = requests.get(url)
            data = res.json()
            items = data.get('item', [])
            
            skipped_count = 0
            for item in items:
                isbn = item.get('isbn13', '')
                
                # [중복 체크]
                if not isbn or isbn in existing_isbns:
                    skipped_count += 1
                    continue
                    
                # [현재 배치 내 중복 체크]
                if any(b['fields']['isbn13'] == isbn for b in all_books):
                    continue

                book_data = {
                    "model": "books.book",
                    "pk": current_pk,
                    "fields": {
                        "title": item.get('title', ''),
                        "author": item.get('author', ''),
                        "description": item.get('description', ''),
                        "isbn13": item.get('isbn13', ''),
                        "cover": item.get('cover', ''),
                        "pubdate": item.get('pubDate', ''),
                        "publisher": item.get('publisher', ''),
                        "customerReviewRank": item.get('customerReviewRank', 0),
                        "subTitle": item.get('subTitle', ''),
                        "category": map_category(item.get('categoryName', '')),
                        "like_users": []
                    }
                }
                all_books.append(book_data)
                current_pk += 1
            
            print(f"   - Skipped {skipped_count} duplicates.")
            
            if len(all_books) >= 100:
                break
                
        except Exception as e:
            print(f"❌ Error fetching page {page}: {e}")

    # 결과 저장
    output_path = os.path.join(BASE_DIR, 'fixtures', 'new_blogbest.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_books, f, ensure_ascii=False, indent=4)
        
    print(f"✅ Saved {len(all_books)} new unique books to {output_path}")

if __name__ == "__main__":
    fetch_books()
