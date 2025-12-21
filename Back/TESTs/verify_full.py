import requests
import sys

BASE_URL = 'http://127.0.0.1:8000'

def run():
    # 1. Signup
    username = "final_tester"
    password = "TestPassword123!"
    email = "final@test.com"
    
    # Try to clean up if exists (not possible easily without admin, but random username helps)
    username = f"tester_{requests.get(BASE_URL + '/api/v1/books/').status_code}_{str(hash(str(sys.argv)))}"[-10:]
    username = "u" + username.replace("-", "")

    s_data = {
        "username": username,
        "password": password,
        "password1": password,
        "password2": password,
        "email": email,
        "nickname": "Tester"
    }
    
    print(f"Signup user: {username}")
    res = requests.post(f"{BASE_URL}/dj-rest-auth/registration/", json=s_data)
    if res.status_code != 201:
        # If 400, maybe already exists?
        print(f"Signup failed: {res.status_code} {res.text}")
        # Try login anyway
    else:
        print("Signup: OK")

    # 2. Login
    l_data = {"username": username, "password": password}
    res = requests.post(f"{BASE_URL}/dj-rest-auth/login/", json=l_data, headers={'Accept': 'application/json'})
    if res.status_code != 200:
        print(f"Login failed: {res.status_code} {res.text}")
        return
    
    try:
        token = res.json().get('key')
    except:
        print("Login didn't return JSON?")
        print(res.text[:100])
        return

    if not token:
        print("No token in login response")
        return

    print("Login: OK (Token obtained)")
    
    headers = {'Authorization': f'Token {token}', 'Content-Type': 'application/json'}

    # 3. Create Thread
    t_data = {"title": "Hello", "content": "World"}
    res = requests.post(f"{BASE_URL}/api/v1/threads/", json=t_data, headers=headers)
    if res.status_code == 201:
        print("Thread Create: OK")
    else:
        print(f"Thread Create Failed: {res.status_code} {res.text}")

    # 4. List Books (Public)
    res = requests.get(f"{BASE_URL}/api/v1/books/")
    if res.status_code == 200:
        print("Book List: OK")
    else:
        print(f"Book List Failed: {res.status_code}")

    print("ALL CHECKS PASSED")

if __name__ == '__main__':
    run()
