import requests
import json

BASE_URL = 'http://127.0.0.1:8000'

def test_recommendation():
    print("Testing AI Recommendation...")
    
    # 1. 200 OK Case (Normal Request)
    url = f"{BASE_URL}/api/v1/recommendations/"
    payload = {
        "genre": "소설", 
        "mood": "따뜻함",
        "difficulty": "쉬움"
    }
    
    try:
        res = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        
        if res.status_code == 200:
            print("[SUCCESS] Recommendation Request Successful")
            data = res.json()
            print(f"Received {len(data)} recommendations.")
            if len(data) > 0:
                print(f"Top Recommendation: {data[0]['title']}")
                print(f"Reason: {data[0].get('recommend_reason', '')[:50]}...")
            else:
                print("No books returned (Expected 3 usually).")
        else:
            print(f"[FAILED] Status Code: {res.status_code}")
            print(f"Response: {res.text}")

    except Exception as e:
        print(f"[ERROR] Exception occurred: {e}")

if __name__ == "__main__":
    test_recommendation()
