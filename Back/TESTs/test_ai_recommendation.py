
import os
import sys
import json
import django

# Django 환경 설정
# 현재 디렉토리(Back)를 sys.path에 추가하여 book_system 패키지를 찾을 수 있게 함
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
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
        # Normal Cases
        {
            "name": "Case 1: 소설/감동 (Normal)",
            "data": {
                "genre": "소설",
                "mood": "감동적인",
                "difficulty": "중간",
                "extra_request": "삶의 의미를 다시 생각하게 하는 따뜻한 이야기 추천해줘."
            }
        },
        {
            "name": "Case 2: 경제/경영 (Normal)",
            "data": {
                "genre": "경제/경영",
                "mood": "분석적인",
                "difficulty": "어려움",
                "extra_request": "주식 투자의 기초부터 심화까지 다루는 정석적인 책."
            }
        },
        {
            "name": "Case 3: 자기계발 (Normal)",
            "data": {
                "genre": "자기계발",
                "mood": "동기부여",
                "difficulty": "쉬움",
                "extra_request": "게으름을 극복하고 바로 실천하게 만드는 책."
            }
        },
        # Edge Cases
        {
            "name": "Case 4: SF/로맨스 + 모호한 요구 (Edge)",
            "data": {
                "genre": "SF",
                "mood": "로맨틱한",
                "difficulty": "중간",
                "extra_request": "우주를 배경으로 사랑하는데 너무 슬프지 않은 거."
            }
        },
        {
            "name": "Case 5: 상충되는 요구 (Edge)",
            "data": {
                "genre": "공포",
                "mood": "유머러스한",
                "difficulty": "상관없음",
                "extra_request": "무서운데 웃긴 책. 귀신 나오는데 배꼽 잡는 거 있어?"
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
                    for i, book in enumerate(results):
                        f.write(f"  {i+1}. {book.get('title')} (ID: {book.get('id')})\n")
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
