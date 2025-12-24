
import os
import sys
import django

# 1. 경로 및 환경 변수 설정
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')

# 2. Django Setup
django.setup()

from accounts.serializers import UserSerializer

def run_test():
    print("===== UserSerializer Email Validation Test =====")

    # 기본 데이터 셋
    base_data = {
        'username': 'valid_user',
        'password': 'password123',
    }

    # Case 1: Email Field Missing (누락)
    print("\n[Case 1] Email Field Missing")
    data_missing = base_data.copy()
    # email 키 자체를 넣지 않음
    serializer = UserSerializer(data=data_missing)
    if not serializer.is_valid():
        print("✅ SUCCESS: Serializer caught missing email.")
        print("   Errors:", serializer.errors)
    else:
        print("❌ FAILURE: Serializer accepted missing email.")


    # Case 2: Empty String Email (빈 문자열)
    print("\n[Case 2] Empty String Email")
    data_empty = base_data.copy()
    data_empty['email'] = ""
    serializer = UserSerializer(data=data_empty)
    if not serializer.is_valid():
        print("✅ SUCCESS: Serializer caught empty email.")
        print("   Errors:", serializer.errors)
    else:
        print("❌ FAILURE: Serializer accepted empty email.")


    # Case 3: Invalid Email Format (형식 오류)
    print("\n[Case 3] Invalid Email Format")
    data_invalid = base_data.copy()
    data_invalid['email'] = "not-an-email"
    serializer = UserSerializer(data=data_invalid)
    if not serializer.is_valid():
        print("✅ SUCCESS: Serializer caught invalid format.")
        print("   Errors:", serializer.errors)
    else:
        print("❌ FAILURE: Serializer accepted invalid email format.")


    # Case 4: Valid Email (정상 케이스 - 비교군)
    print("\n[Case 4] Valid Email (Happy Path)")
    data_valid = base_data.copy()
    data_valid['email'] = "test@example.com"
    serializer = UserSerializer(data=data_valid)
    if serializer.is_valid():
        print("✅ SUCCESS: Serializer accepted valid email.")
    else:
        print("❌ FAILURE: Serializer rejected valid email.")
        print("   Errors:", serializer.errors)

if __name__ == '__main__':
    run_test()
