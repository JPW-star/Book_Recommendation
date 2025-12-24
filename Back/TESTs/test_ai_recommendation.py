
import os
import sys
import json
import django

# Django 환경 설정
# 현재 디렉토리(Back)를 sys.path에 추가하여 book_system 패키지를 찾을 수 있게 함
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'book_system.settings')
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

def run_tests():
    # 1. 테스트 유저 생성 및 로그인
    User = get_user_model()
    username = "testuser_ai"
    password = "testpassword123"
    
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password(password)
        user.save()
        print(f"✅ 테스트 유저 생성: {username}")
    else:
        print(f"✅ 테스트 유저 로드: {username}")

    client = APIClient()
    client.force_authenticate(user=user)

    # 2. 테스트 케이스 정의
    test_cases = [
        # [Test 1] 극단적 단답형 - 재미 추구
        {
            "name": "Case 1: 소설 (킬링타임)",
            "data": {
                "genre": "소설",
                "mood": "유머러스한",
                "difficulty": "쉬움",
                "extra_request": "킬링타임용"
            }
        },
        # [Test 2] 극단적 단답형 - 욕망 표출
        {
            "name": "Case 2: 경제/경영 (부자)",
            "data": {
                "genre": "경제/경영",
                "mood": "희망찬",
                "difficulty": "쉬움",
                "extra_request": "부자 되는 법"
            }
        },
        # [Test 3] 극단적 단답형 - 감정 호소
        {
            "name": "Case 3: 시/에세이 (힘듦)",
            "data": {
                "genre": "시/에세이",
                "mood": "잔잔한",
                "difficulty": "쉬움",
                "extra_request": "힘들어"
            }
        },
        # [Test 4] 극단적 단답형 - 지적 허영
        {
            "name": "Case 4: 인문/사회/역사 (지식)",
            "data": {
                "genre": "인문/사회/역사",
                "mood": "지적인",
                "difficulty": "중간",
                "extra_request": "지적 대화"
            }
        },
        # [Test 5] 극단적 단답형 - 로맨스
        {
            "name": "Case 5: 소설 (로맨스)",
            "data": {
                "genre": "소설",
                "mood": "로맨틱한",
                "difficulty": "쉬움",
                "extra_request": "설레는 거"
            }
        }
    ]

    output_file = "ai_test_results.txt"
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("===== AI 추천 시스템 테스트 결과 (개선된 로직) =====\n\n")

        for idx, case in enumerate(test_cases):
            print(f"\n🚀 Running {case['name']}...")
            f.write(f"[{case['name']}]\n")
            f.write(f"Input: {json.dumps(case['data'], ensure_ascii=False)}\n")
            
            try:
                # URL 수정됨
                response = client.post('/api/v1/recommendations/', case['data'], format='json')
                
                if response.status_code == 200:
                    results = response.json()
                    f.write(f"Status: Success (200)\n")
                    f.write(f"Count: {len(results)}\n")
                    
                    # 1. Query Expansion Check
                    expanded_query = response.headers.get('X-Expanded-Query')
                    if expanded_query:
                        from urllib.parse import unquote
                        decoded_query = unquote(expanded_query)
                        f.write(f"[Query Expansion Detected]\n")
                        f.write(f"{decoded_query}\n\n")
                    else:
                        f.write(f"[No Query Expansion]\n\n")

                    # 2. Result Validation
                    for i, book in enumerate(results):
                        category_valid = (book.get('category_name') == case['data']['genre'])
                        valid_mark = "✅" if category_valid else "❌ (Category Mismatch)"
                        
                        f.write(f"  {i+1}. {book.get('title')} (ID: {book.get('id')})\n")
                        f.write(f"     Category: {book.get('category_name')} {valid_mark}\n")
                        f.write(f"     Reason: {book.get('recommend_reason')}\n")
                else:
                    f.write(f"Status: Failed ({response.status_code})\n")
                    f.write(f"Error: {response.content.decode('utf-8')}\n")
            
            except Exception as e:
                f.write(f"Status: Error\n")
                f.write(f"Exception: {str(e)}\n")
            
            f.write("\n" + "="*50 + "\n\n")

    print(f"\n✅ 테스트 완료! 결과 파일 생성됨: {output_file}")

if __name__ == "__main__":
    run_tests()
