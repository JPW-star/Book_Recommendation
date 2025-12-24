
import os
import sys
import django

# 1. 경로 및 환경 변수 설정 (테스트 실행을 위해 필수)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')

# 2. Django Setup
django.setup()

def run_test():
    print("===== User Update Test (account_management) =====")
    
    from django.contrib.auth import get_user_model
    from rest_framework.test import APIRequestFactory, force_authenticate
    from accounts.views import account_management
    
    User = get_user_model()
    
    # 1. 테스트 유저 생성
    username = 'update_tester'
    try:
        user = User.objects.get(username=username)
        user.delete()
    except User.DoesNotExist:
        pass
        
    user = User.objects.create_user(username=username, email='old@test.com', password='pw')
    print(f"✅ User created: {user.username} ({user.email})")

    # 2. API Request Factory 생성
    factory = APIRequestFactory()
    
    # [Case 1] 이메일 수정 시도 (comments 등 역참조 필드 없이 보냄)
    new_email = 'new@test.com'
    request = factory.put('/accounts/update/', {'email': new_email}, format='json')
    force_authenticate(request, user=user)
    
    print("\n[Step 1] Sending PUT request with only 'email'...")
    response = account_management(request)
    
    if response.status_code == 200:
        print("✅ SUCCESS: Profile updated successfully.")
        print("   Response Data:", response.data['email'])
        
        user.refresh_from_db()
        if user.email == new_email:
            print("   DB Check: Email updated correctly.")
        else:
            print("   ❌ DB Check Failed.")
    else:
        print("❌ FAILURE: Update failed.")
        print("   Status Code:", response.status_code)
        print("   Data:", response.data)

    # [Case 2] read_only 필드(예: reputation) 수정 시도 -> 무시되어야 함
    print("\n[Step 2] Trying to hack reputation (read_only check)...")
    hack_data = {'reputation': 99999}
    request = factory.put('/accounts/update/', hack_data, format='json')
    force_authenticate(request, user=user)
    
    response = account_management(request)
    user.refresh_from_db()
    
    if user.reputation == 0:
        print("✅ SUCCESS: Reputation did not change (read-only respected).")
    else:
        print(f"❌ FAILURE: Reputation changed to {user.reputation}!")

if __name__ == '__main__':
    run_test()
