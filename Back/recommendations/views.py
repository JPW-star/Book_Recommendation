import os
import json
from openai import OpenAI
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from books.models import Book
from books.serializers import BookListSerializer
from django.db.models import Q

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def recommend_books(request):
    # 유저 선택 데이터 추출
    genre = request.data.get('genre')
    mood = request.data.get('mood')
    difficulty = request.data.get('difficulty')
    extra_request = request.data.get('extra_request', '')
    
    if not all([genre, mood, difficulty]):
        return Response(
            {"error": "필수 입력 항목(genre, mood, difficulty)이 누락되었습니다."}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # API 키 확인 (환경변수에서 직접 읽기)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return Response({"error": "API Key가 설정되지 않았습니다."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # 1. DB에서 해당 장르의 도서 리스트 추출 (Context 후보군)
    candidate_books = list(Book.objects.filter(category__name=genre).order_by('-customerReviewRank')[:100])
    candidate_titles = [book.title for book in candidate_books]
    
    if not candidate_titles:
        return Response({"error": "해당 장르의 도서 데이터가 부족합니다."}, status=status.HTTP_404_NOT_FOUND)

    print(f"\n[AI Recommendation] 요청 수신 (장르: {genre}, 분위기: {mood})") 
    
    client = OpenAI(
        api_key=api_key,
        base_url="https://gms.ssafy.io/gmsapi/api.openai.com/v1"
    )
    
    # 2. 프롬프트 조립 (Context Injection)
    system_prompt = f"""
    너는 도서 추천 전문가야. 
    반드시 아래 제공된 [도서 목록] 내에 있는 책 중에서만 추천을 해야 해. 목록에 없는 책은 절대 추천하지 마.
    응답은 반드시 JSON 형식이어야 해.
    
    [도서 목록]
    {", ".join(candidate_titles)}
    
    응답 형식: {{"recommendations": [{{"title": "정확한 책 제목", "reason": "추천 이유"}}]}}
    """
    
    user_prompt = f"장르: {genre}, 분위기: {mood}, 난이도: {difficulty}. "
    if extra_request:
        user_prompt += f"추가 요청: {extra_request}"
    user_prompt += " 이 조건에 가장 잘 맞는 도서 3권을 추천해줘."
    
    try:
        print("[AI Recommendation] SSAFY GMS 서버로 AI 호출을 시작합니다...")
        
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={ "type": "json_object" },
            timeout=45.0  # GMS 특성상 여유 있게 45초 설정
        )
        
        print("[AI Recommendation] AI로부터 응답 수신 완료!")
        
        ai_data = json.loads(response.choices[0].message.content)
        recommendations = ai_data.get('recommendations', [])
        
        final_results = []
        added_book_ids = set()
        
        # 메모리 상에서 매칭
        for item in recommendations:
            ai_title = item.get('title', '').strip()
            ai_reason = item.get('reason', '')
            
            if not ai_title: continue

            matched_book = None
            for book in candidate_books:
                if ai_title in book.title or book.title in ai_title:
                    matched_book = book
                    break
            
            if matched_book and matched_book.id not in added_book_ids:
                serializer = BookListSerializer(matched_book)
                book_data = serializer.data
                book_data['recommend_reason'] = ai_reason
                final_results.append(book_data)
                added_book_ids.add(matched_book.id)

        # Fallback
        if not final_results:
            print("[AI Recommendation] 매칭된 도서가 없어 Fallback 로직을 실행합니다.")
            fallback_books = candidate_books[:3]
            for b in fallback_books:
                serializer = BookListSerializer(b)
                book_data = serializer.data
                book_data['recommend_reason'] = "AI가 추천한 도서를 찾을 수 없어, 해당 장르의 인기 도서를 추천해 드립니다."
                final_results.append(book_data)
                
        print(f"[AI Recommendation] 최종 {len(final_results)}권의 추천 도서를 반환합니다.\n")
        return Response(final_results)
        
    except Exception as e:
        print(f"[AI Recommendation] 오류 발생: {str(e)}")
        return Response({"error": f"AI 호출 중 오류가 발생했습니다: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
