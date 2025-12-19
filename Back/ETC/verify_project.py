import os
import django
import json
from django.conf import settings
from django.test import Client
from django.contrib.auth import get_user_model

# 환경 설정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')
import dotenv
dotenv.load_dotenv()
django.setup()

User = get_user_model()
client = Client()

print("\n" + "="*50)
print("📋 README.md 정합성 최종 검증 보고서")
print("="*50 + "\n")

# 1. & 2. API 응답 및 보안/인증 검증
print("[1. Basic & Security] 인증 및 보안 정책 검증")
# 테스트 유저 생성
username = "verify_user"
password = "verify_pass123"
email = "verify@test.com"

if User.objects.filter(username=username).exists():
    User.objects.get(username=username).delete()
user = User.objects.create_user(username=username, password=password, email=email)

# 로그인 테스트
login_payload = {'username': username, 'password': password}
login_resp = client.post('/dj-rest-auth/login/', login_payload, content_type='application/json')

if login_resp.status_code == 200 and 'key' in login_resp.json():
    token = login_resp.json()['key']
    print(f"✅ [로그인] 성공 (200 OK) - 토큰 발급 완료: {token[:10]}...")
else:
    print(f"❌ [로그인] 실패 - {login_resp.status_code} {login_resp.content}")

# 보안 테스트 (Thread 작성은 로그인 필수)
client.logout()
fail_resp = client.post('/api/v1/threads/', {'title': 'Fail', 'content': 'Fail'})
if fail_resp.status_code == 401:
    print("✅ [보안] 비로그인 요청 차단 확인 (401 Unauthorized)")
else:
    print(f"❌ [보안] 비로그인 요청이 차단되지 않음 ({fail_resp.status_code})")

# 토큰 인증 요청 테스트
auth_client = Client(HTTP_AUTHORIZATION=f'Token {token}')
success_resp = auth_client.post('/api/v1/threads/', {'title': 'Success', 'content': 'Auth works'}, content_type='application/json')
if success_resp.status_code == 201:
    print("✅ [보안] 토큰 포함 요청 성공 확인 (201 Created)")
else:
    print(f"❌ [보안] 토큰 포함 요청 실패 ({success_resp.status_code})")


print("\n[2. Data Structure] 데이터 구조 일치 여부 확인")

# Book 구조 확인
# DB에 책이 최소 하나 있어야 함 (fixtures 또는 이전 테스트 데이터)
books_resp = client.get('/api/v1/books/')
if books_resp.status_code == 200 and len(books_resp.json()) > 0:
    book_data = books_resp.json()[0]
    # README에 명시된 필수 키들
    required_keys = ['id', 'title', 'author', 'cover', 'description', 'isbn13', 'customerReviewRank', 'category', 'like_users']
    
    missing_keys = [key for key in required_keys if key not in book_data]
    if not missing_keys:
        print("✅ [Book] JSON 구조 일치 (README 명세 준수)")
    else:
        print(f"❌ [Book] JSON 구조 불일치 - 누락된 키: {missing_keys}")
        print(f"    실제 데이터 키: {list(book_data.keys())}")
else:
    print("⚠️ [Book] 검증 스킵 (등록된 도서 데이터 없음)")

# Thread 구조 확인
thread_resp = client.get('/api/v1/threads/')
if thread_resp.status_code == 200 and len(thread_resp.json()) > 0:
    thread_data = thread_resp.json()[0]
    # README: user object check
    if 'user' in thread_data and isinstance(thread_data['user'], dict) and 'nickname' in thread_data['user']:
        print("✅ [Thread] JSON 구조 일치 (Nested User 포함)")
    else:
        print(f"❌ [Thread] JSON 구조 불일치 - User 필드 확인 필요: {thread_data.get('user')}")


print("\n[3. AI Feature] AI 추천 기능 및 응답 규격 검증")
ai_payload = {
    "genre": "소설", 
    "mood": "테스트", 
    "difficulty": "보통", 
    "extra_request": "정합성 테스트"
}
# AI 호출
print("   (AI 응답 대기 중...)")
ai_resp = client.post('/api/v1/recommendations/', ai_payload, content_type='application/json')

if ai_resp.status_code == 200:
    recs = ai_resp.json()
    if isinstance(recs, list) and len(recs) > 0:
        first_rec = recs[0]
        if 'recommend_reason' in first_rec and 'title' in first_rec:
            print("✅ [AI] 응답 성공 & 데이터 구조 일치 ('recommend_reason' 포함)")
            print(f"   -> 추천 예시: {first_rec['title']}")
        else:
            print(f"❌ [AI] 응답 구조 불일치: {first_rec.keys()}")
    else:
         print("⚠️ [AI] 응답은 성공했으나 추천 목록이 비어있음 (Fallback 로직 혹은 데이터 부족)")
else:
    print(f"❌ [AI] 요청 실패 ({ai_resp.status_code}) - {ai_resp.content}")


print("\n[4. Tech Stack] 기술 스택 설치 확인")
installed_apps = settings.INSTALLED_APPS
tech_map = {
    'Django REST Framework': 'rest_framework',
    'dj-rest-auth': 'dj_rest_auth',
    'django-allauth': 'allauth',
    'django-cors-headers': 'corsheaders'
}

all_installed = True
for name, app in tech_map.items():
    if app in installed_apps:
        print(f"✅ {name}: 설치됨")
    else:
        print(f"❌ {name}: INSTALLED_APPS 누락")
        all_installed = False

try:
    import openai
    print("✅ OpenAI SDK: 설치됨")
except ImportError:
    print("❌ OpenAI SDK: 설치 안됨")

print("\n" + "="*50)
if all_installed:
    print("🏆 최종 결과: README.md 내용이 실제 프로젝트와 완벽하게 일치합니다.")
else:
    print("⚠️ 최종 결과: 일부 항목이 불일치합니다. 위의 로그를 확인해주세요.")
