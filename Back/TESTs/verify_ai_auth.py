import requests
import sys

BASE_URL = 'http://127.0.0.1:8000'

def test_ai_auth():
    print("=== AI Recommendation Auth Logic Verification ===")

    # 1. Test without Auth (Should Fail)
    print("\n[Step 1] Testing WITHOUT Authentication...")
    url = f"{BASE_URL}/api/v1/recommendations/"
    payload = {
        "genre": "소설", 
        "mood": "따뜻함",
        "difficulty": "쉬움"
    }
    
    try:
        res = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        
        if res.status_code == 401 or res.status_code == 403:
            print(f"[PASS] Access Denied as expected. Status Code: {res.status_code}")
            print(f"Response: {res.json()}")
        else:
            print(f"[FAIL] Expected 401 Unauthorized, but got {res.status_code}")
            print(f"Response: {res.text[:200]}")
            return # Stop if security check fails isn't critical but good to note
            
    except Exception as e:
        print(f"[ERROR] Step 1 Exception: {e}")
        return

    # 2. Login to get Token
    print("\n[Step 2] preparing Valid User & Token...")
    username = "auth_tester"
    password = "TestPassword123!"
    
    # Try Signup (ignore if exists)
    s_data = {
        "username": username,
        "password": password,
        "password1": password,
        "password2": password,
        "email": "authtest@test.com",
        "nickname": "AuthTester"
    }
    requests.post(f"{BASE_URL}/dj-rest-auth/registration/", json=s_data)
    
    # Login
    l_data = {"username": username, "password": password}
    res = requests.post(f"{BASE_URL}/dj-rest-auth/login/", json=l_data, headers={'Accept': 'application/json'})
    
    token = None
    if res.status_code == 200:
        token = res.json().get('key')
        print(f"[PASS] Login Successful. Token obtained.")
    else:
        print(f"[FAIL] Login Failed: {res.status_code}")
        print(res.text)
        return

    # 3. Test with Auth (Should Success)
    print("\n[Step 3] Testing WITH Authentication...")
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    try:
        res = requests.post(url, json=payload, headers=headers)
        
        if res.status_code == 200:
            data = res.json()
            print(f"[PASS] Authorized Request Successful (Status: 200).")
            print(f"Received {len(data)} recommendations.")
            if len(data) > 0:
                print(f"Sample: {data[0]['title']} - {data[0].get('recommend_reason', '')[:30]}...")
        else:
            print(f"[FAIL] Authorized Request Failed. Status: {res.status_code}")
            print(f"Response: {res.text}")

    except Exception as e:
        print(f"[ERROR] Step 3 Exception: {e}")

if __name__ == "__main__":
    test_ai_auth()
