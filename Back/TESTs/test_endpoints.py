import requests
import json
import time

BASE_URL = 'http://127.0.0.1:8000'

def print_result(name, response):
    status = "SUCCESS" if 200 <= response.status_code < 300 else "FAILED"
    print(f"[{status}] {name}: {response.status_code}")
    if status == "FAILED":
        try:
            print(f"Response JSON: {response.json()}")
        except:
            print(f"Response Text: {response.text}")
    return response

def run_tests():
    print("Starting API Tests...")
    
    # 1. Signup
    username = f"user_{int(time.time())}"
    password = "testpassword123"
    email = f"{username}@test.com"
    
    signup_data = {
        "username": username,
        "password": password,
        "password1": password,
        "password2": password,
        "email": email,
        "nickname": f"Nick_{username}"
    }
    
    # Note: adjust endpoint based on README: /dj-rest-auth/registration/
    print(f"\n1. Signup ({username})")
    try:
        res = requests.post(f"{BASE_URL}/dj-rest-auth/registration/", data=signup_data)
        print_result("Signup", res)
    except Exception as e:
        print(f"Signup failed with error: {e}")
        return

    print("\n2. Login")
    login_data = {
        "username": username,
        "password": password
    }
    headers_json = {"Accept": "application/json"}
    res = requests.post(f"{BASE_URL}/dj-rest-auth/login/", json=login_data, headers=headers_json)
    print_result("Login", res)
    
    token = None
    if res.status_code == 200:
        try:
            data = res.json()
            token = data.get('key')
            print(f"Token obtained: {token}")
        except Exception as e:
            print(f"Login JSON Decode Error: {e}")
            print(f"Login Response Text: {res.text[:500]}")

    if not token:
        print("Cannot proceed without token.")
        return

    headers = {
        "Authorization": f"Token {token}"
    }

    # 3. Profile
    print("\n3. Profile")
    res = requests.get(f"{BASE_URL}/api/v1/accounts/profile/{username}/")
    print_result("Profile Fetch", res)

    # 4. Book List
    print("\n4. Book List")
    res = requests.get(f"{BASE_URL}/api/v1/books/")
    print_result("Book List", res)
    
    book_id = None
    if res.status_code == 200:
        books = res.json()
        if isinstance(books, list) and len(books) > 0:
            book_id = books[0]['id']
            print(f"Found book ID: {book_id}")
        elif isinstance(books, dict) and 'results' in books: # Pagination case
             if len(books['results']) > 0:
                book_id = books['results'][0]['id']
                print(f"Found book ID (paginated): {book_id}")
    
    if book_id:
        # 5. Book Detail
        print("\n5. Book Detail")
        res = requests.get(f"{BASE_URL}/api/v1/books/{book_id}/")
        print_result("Book Detail", res)

        # 6. Book Like
        print("\n6. Book Like")
        res = requests.post(f"{BASE_URL}/api/v1/books/{book_id}/likes/", headers=headers)
        print_result("Book Like", res)

    # 7. Create Thread
    print("\n7. Create Thread")
    thread_data = {
        "title": "Test Thread Title",
        "content": "This is a test thread content.",
        "category": 1 # Assuming category 1 exists or is not required? Checking model later if fails.
        # Check README: Thread json example doesn't show category in request but let's try basic fields.
    }
    # Double check Thread model or serializer fields if this fails.
    # README says: /api/v1/threads/
    res = requests.post(f"{BASE_URL}/api/v1/threads/", json=thread_data, headers=headers)
    print_result("Create Thread", res)
    
    thread_id = None
    if res.status_code == 201:
        thread_id = res.json().get('id')
        print(f"Created Thread ID: {thread_id}")

    # 8. List Threads
    print("\n8. List Threads")
    res = requests.get(f"{BASE_URL}/api/v1/threads/")
    print_result("List Threads", res)

    if thread_id:
        # 9. Create Comment
        print("\n9. Create Comment")
        comment_data = {
            "content": "Test comment content"
        }
        res = requests.post(f"{BASE_URL}/api/v1/threads/{thread_id}/comments/", json=comment_data, headers=headers)
        print_result("Create Comment", res)

    # 10. AI Recommendation
    print("\n10. AI Recommendation")
    rec_data = {
        "genre": "소설",
        "mood": "힐링",
        "difficulty": "가벼운",
        "extra_request": "Test request"
    }
    # Note: content-type json
    res = requests.post(f"{BASE_URL}/api/v1/recommendations/", json=rec_data, headers={"Content-Type": "application/json"})
    print_result("AI Recommendation", res)

if __name__ == "__main__":
    run_tests()
