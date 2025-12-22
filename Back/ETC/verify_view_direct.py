
import os
import sys
import django
import json
import time
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

env_path = os.path.join(BASE_DIR, '.env')
load_dotenv(env_path)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "book_system.settings")
django.setup()

from rest_framework.test import APIRequestFactory, force_authenticate
from django.contrib.auth import get_user_model
from recommendations.views import recommend_books

User = get_user_model()

# 로그 파일로 출력 리다이렉션
sys.stdout = open('test_results.txt', 'w', encoding='utf-8')

def run_test_cases():
    print("🚀 [종합 검증] AI 다양성 및 한계 테스트 (5 Cases)\n")
    
    # 테스트용 임시 유저
    user, _ = User.objects.get_or_create(username="test_user_multi", defaults={'password': '123'})
    factory = APIRequestFactory()

    test_cases = [
        {
            "name": "[대중] 힐링/위로",
            "payload": {
                "genre": "에세이", "mood": "차분한", "difficulty": "쉬움",
                "extra_request": "지치고 힘들 때 위로가 되는 따뜻한 이야기"
            }
        },
        {
            "name": "[대중] 자기계발",
            "payload": {
                "genre": "자기계발", "mood": "열정적인", "difficulty": "보통",
                "extra_request": "성공한 사람들의 습관이나 마인드셋, 부자 되는 법"
            }
        },
        {
            "name": "[대중] 스릴러/미스터리",
            "payload": {
                "genre": "소설", "mood": "긴박한", "difficulty": "보통",
                "extra_request": "범인을 쫓는 긴박한 추격전과 소름 돋는 반전"
            }
        },
        {
            "name": "[Edge] 추상적/감각적 표현",
            "payload": {
                "genre": "소설", "mood": "복잡미묘한", "difficulty": "어려움",
                "extra_request": "보라색 맛이 나는 몽환적인 새벽 2시의 느낌. 꿈인지 현실인지 모를 모호함."
            }
        },
        {
            "name": "[Edge] 시대극+크리처 (조선 좀비)",
            "payload": {
                "genre": "소설", "mood": "무서운", "difficulty": "보통",
                "extra_request": "조선시대를 배경으로 한 좀비와의 사투. 칼과 활로 싸우는 액션."
            }
        }
    ]

    for i, case in enumerate(test_cases, 1):
        print(f"==================================================")
        print(f"🧪 Case {i}. {case['name']}")
        print(f"   질문: {case['payload']['extra_request']}")
        
        request = factory.post(
            '/api/v1/recommendations/', 
            data=case['payload'], 
            format='json'
        )
        force_authenticate(request, user=user)
        request.user = user

        start_time = time.time()
        try:
            response = recommend_books(request)
            duration = time.time() - start_time
            
            if response.status_code == 200:
                print(f"✅ 응답 성공 ({duration:.2f}s)")
                for item in response.data:
                    title = item.get('title')
                    reason = item.get('recommend_reason')
                    # 출력 포맷팅
                    print(f"   📖 {title}")
                    print(f"      ↳ {reason[:80]}...") 
            else:
                print(f"❌ 실패 (Status {response.status_code})")
                print(response.data)
                
        except Exception as e:
            print(f"❌ 시스템 에러: {e}")
            
        print("\n")
        time.sleep(1) # API 호출 간격

if __name__ == "__main__":
    run_test_cases()
