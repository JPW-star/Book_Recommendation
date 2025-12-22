import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# === 수정할 변수 ===
START_PAGE = 21  # 시작 페이지
END_PAGE = 200   # 종료 페이지 (200페이지 * 50권 = 약 10,000권)
# =================

# Aladin TTB Key
TTB_KEY = os.environ.get('ALADIN_TTB_KEY', 'YOUR_TTB_KEY_HERE')

def fetch_bestsellers(page):
    url = "http://www.aladin.co.kr/ttb/api/ItemList.aspx"
    params = {
        'ttbkey': TTB_KEY,
        'QueryType': 'Bestseller',
        'MaxResults': 50,
        'start': page,
        'SearchTarget': 'Book',
        'output': 'js',
        'Version': '20131101'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        books_fixture = []
        if page == 1:
            books_fixture.append({
                "model": "books.category", "pk": 1, "fields": {"name": "베스트셀러"}
            })

        if 'item' in data:
            pk_offset = (page - 1) * 50
            for index, item in enumerate(data['item']):
                books_fixture.append({
                    "model": "books.book",
                    "pk": pk_offset + index + 1,
                    "fields": {
                        "title": item.get('title', ''),
                        "author": item.get('author', ''),
                        "description": item.get('description', ''),
                        "isbn13": item.get('isbn13', ''),
                        "cover": item.get('cover', '').replace('coversum', 'cover500'),
                        "pubdate": item.get('pubDate', ''),
                        "publisher": item.get('publisher', ''),
                        "customerReviewRank": item.get('customerReviewRank', 0),
                        "subTitle": '',
                        "category": 1, 
                        "like_users": []
                    }
                })
        
        filename = f'fixtures/bestsellers_p{page}.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(books_fixture, f, ensure_ascii=False, indent=4)
        print(f"Page {page} saved.")
        return True
    except Exception as e:
        print(f"Error on page {page}: {e}")
        return False

if __name__ == "__main__":
    import time
    for p in range(START_PAGE, END_PAGE + 1):
        if fetch_bestsellers(p):
            time.sleep(0.5) # API Rate limit 방지
        else:
            print("Stopping due to error.")
            break
    print("All requested pages fetched.")
