
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')
django.setup()

def run_test():
    from django.conf import settings
    # 1. 설정 확인
    print(f"DEBUG: REST_AUTH_SERIALIZERS = {getattr(settings, 'REST_AUTH_SERIALIZERS', 'NOT SET')}")

    from rest_framework.test import APIClient
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # 2. 유저 생성
    try:
        user = User.objects.get(username='res_tester')
        user.delete()
    except: pass
    user = User.objects.create_user(username='res_tester', email='t@t.com', password='p', reputation=99, rank='R5')

    # 3. 요청
    client = APIClient()
    client.force_authenticate(user=user)
    res = client.get('/dj-rest-auth/user/')
    
    # 4. 검증 (한 줄 출력)
    keys = list(res.data.keys())
    print(f"KEYS: {keys}")
    
    if 'reputation' in keys and res.data['reputation'] == 99:
        print("✅ PASS: Reputation is present and correct.")
    else:
        print("❌ FAIL: Reputation missing or wrong.")

if __name__ == '__main__':
    run_test()
