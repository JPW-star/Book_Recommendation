import requests
import time
import sys

BASE_URL = 'http://127.0.0.1:8000'

def run_test():
    print("Test: Verify 'book' field in user threads...")

    # 1. Signup/Login
    username = f"test_user_{int(time.time())}"
    password = "password123"
    
    # Signup
    signup_resp = requests.post(f"{BASE_URL}/dj-rest-auth/registration/", data={
        "username": username, "password": password, "password1": password, "email": f"{username}@test.com"
    })
    
    if signup_resp.status_code != 201:
        print(f"Signup failed: {signup_resp.status_code} {signup_resp.text}")
        return False

    # Login
    login_resp = requests.post(f"{BASE_URL}/dj-rest-auth/login/", json={
        "username": username, "password": password
    })
    token = login_resp.json().get('key')
    headers = {"Authorization": f"Token {token}"}

    # 2. Get a Book ID (Assume at least one book exists from fixtures)
    books_resp = requests.get(f"{BASE_URL}/api/v1/books/")
    if books_resp.status_code != 200:
        print("Failed to get books")
        return False
    
    books = books_resp.json()
    # Handle pagination if necessary, though simpler is to check list or results
    if isinstance(books, dict) and 'results' in books:
        books = books['results']
    
    if not books:
        print("No books found to attach thread to.")
        return False
    
    book_id = books[0]['id']
    print(f"Using Book ID: {book_id}")

    # 3. Create a Thread
    thread_data = {
        "title": "My Test Thread",
        "content": "Content with book link",
        "book": book_id
    }
    create_resp = requests.post(f"{BASE_URL}/api/v1/threads/", json=thread_data, headers=headers)
    if create_resp.status_code != 201:
        print(f"Failed to create thread: {create_resp.status_code} {create_resp.text}")
        return False
    
    print("Thread created successfully.")

    # 4. Fetch Profile
    profile_resp = requests.get(f"{BASE_URL}/api/v1/accounts/profile/{username}/", headers=headers)
    if profile_resp.status_code != 200:
        print(f"Failed to fetch profile: {profile_resp.status_code} {profile_resp.text}")
        return False
    
    profile_data = profile_resp.json()
    threads = profile_data.get('threads', [])
    
    if not threads:
        print("Profile threads list is empty!")
        return False
    
    first_thread = threads[0]
    print(f"First thread in profile: {first_thread}")

    if 'book' in first_thread:
        print("SUCCESS: 'book' field found in thread data.")
        print(f"Book value: {first_thread['book']}")
        return True
    else:
        print("FAILURE: 'book' field NOT found in thread data.")
        return False

if __name__ == "__main__":
    if run_test():
        sys.exit(0)
    else:
        sys.exit(1)
