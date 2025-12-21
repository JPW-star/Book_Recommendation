import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_top_endpoints():
    print("\n--- Testing Top 5 Endpoints ---")
    
    # 1. Top Books
    print("\n1. Testing Top Books (/books/top/)")
    try:
        response = requests.get(f"{BASE_URL}/books/top/")
        if response.status_code == 200:
            data = response.json()
            print(f"[SUCCESS] Received {len(data)} books")
            for i, book in enumerate(data):
                print(f"  {i+1}. {book.get('title')} (Rank: {book.get('customerReviewRank')})")
        else:
            print(f"[FAILED] Status Code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"[ERROR] {e}")

    # 2. Top Threads
    print("\n2. Testing Top Threads (/threads/top/)")
    try:
        response = requests.get(f"{BASE_URL}/threads/top/")
        if response.status_code == 200:
            data = response.json()
            print(f"[SUCCESS] Received {len(data)} threads")
            for i, thread in enumerate(data):
                print(f"  {i+1}. {thread.get('title')} (Likes: {thread.get('like_count')})")
        else:
            print(f"[FAILED] Status Code: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    test_top_endpoints()
