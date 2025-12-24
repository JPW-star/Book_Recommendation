
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')
django.setup()

def run_test():
    print("===== Custom Registration Email Test =====")
    
    # Imports must be here
    from rest_framework.test import APIRequestFactory
    from accounts.serializers import CustomRegisterSerializer
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Clean up
    try:
        User.objects.filter(username__startswith='reg_test').delete()
    except: pass

    base_data = {
        'username': 'reg_test_user',
        'password': 'StrongPassword123!',
        'password_confirm': 'StrongPassword123!',
        'password1': 'StrongPassword123!',
        'password2': 'StrongPassword123!',
    }

    # Case 1: Email 누락 (Missing)
    print("\n[Case 1] Email Missing Check")
    data_missing = base_data.copy() # Email key 없음
    serializer = CustomRegisterSerializer(data=data_missing)
    if not serializer.is_valid():
        print("✅ SUCCESS: Missing email caught.")
        print("   Errors:", serializer.errors)
    else:
        print("❌ FAILURE: Missing email accepted!")

    # Case 2: Email 빈 값 (Empty)
    print("\n[Case 2] Email Empty Check")
    data_empty = base_data.copy()
    data_empty['email'] = ""
    serializer = CustomRegisterSerializer(data=data_empty)
    if not serializer.is_valid():
        print("✅ SUCCESS: Empty email caught.")
        print("   Errors:", serializer.errors)
    else:
        print("❌ FAILURE: Empty email accepted!")

    # Case 3: 정상 가입 (Happy Path)
    print("\n[Case 3] Valid Registration")
    data_valid = base_data.copy()
    data_valid['username'] = 'reg_test_valid'
    data_valid['email'] = 'valid@regcheck.com'
    serializer = CustomRegisterSerializer(data=data_valid)
    if serializer.is_valid():
        factory = APIRequestFactory()
        request = factory.post('/registration/')
        try:
            user = serializer.save(request)
            print("✅ SUCCESS: Registration successful.")
            print(f"   Created User: {user.username}, Email: {user.email}")
        except Exception as e:
            print(f"❌ FAILURE: Save Error - {e}")
    else:
        print("❌ FAILURE: Valid data rejected.")
        print("   Errors:", serializer.errors)

if __name__ == '__main__':
    run_test()
