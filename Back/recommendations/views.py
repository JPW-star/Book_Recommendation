
import os
import json
import chromadb
from openai import OpenAI
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from books.models import Book
from books.serializers import BookListSerializer
from django.conf import settings

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def recommend_books(request):
    # 0. 입력 검증
    genre = request.data.get('genre')
    mood = request.data.get('mood')
    difficulty = request.data.get('difficulty')
    extra_request = request.data.get('extra_request', '')
    
    if not all([genre, mood, difficulty]):
        return Response(
            {"error": "필수 입력 항목이 누락되었습니다."}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 1. API Client 설정
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return Response({"error": "API Key Missing"}, status=500)
        
    client = OpenAI(
        api_key=api_key,
        base_url="https://gms.ssafy.io/gmsapi/api.openai.com/v1"
    ) # Embedding & LLM Client
    
    try:
        # 2. Vector Search (Retrieval)
        print(f"\n[AI] 1. Vector Search 시작... (질문: {extra_request or mood})")
        
        # 2-1. 사용자 질문을 임베딩 (검색어 구성: 장르 + 분위기 + 추가요청)
        query_text = f"{genre} 장르의 {mood} 분위기 책. {extra_request}"
        
        # 2-2. 질문 임베딩 생성
        emb_response = client.embeddings.create(
            input=query_text,
            model="text-embedding-3-small"
        )
        query_vector = emb_response.data[0].embedding
        
        # 2-3. ChromaDB 검색
        persist_directory = os.path.join(settings.BASE_DIR, 'vector_storage')
        chroma_client = chromadb.PersistentClient(path=persist_directory)
        collection = chroma_client.get_or_create_collection(name="books_v1")
        
        # Top 50 검색
        search_results = collection.query(
            query_embeddings=[query_vector],
            n_results=50
        )
        
        # 검색된 도서 ID 추출
        searched_book_ids = [int(id) for id in search_results['ids'][0]]
        
        # DB에서 실제 객체 가져오기 (순서 유지 필요 시 로직 추가 필요, 여기선 DB 쿼리 후 매칭)
        # ID 순서대로 가져오면 랭킹이 깨지므로, vector rank 순서대로 정렬해야 함
        fetched_books = list(Book.objects.filter(id__in=searched_book_ids))
        book_map = {b.id: b for b in fetched_books}
        
        candidate_books = []
        for bid in searched_book_ids:
            if bid in book_map:
                candidate_books.append(book_map[bid])
                
        # 3. LLM Recommendation (Generation)
        # Context Enriching: 후보 도서의 ID, 제목, 설명(앞부분)을 포함
        candidate_context = ""
        for b in candidate_books:
            # 설명이 너무 길면 자름 (토큰 절약)
            desc_preview = b.description[:200] + "..." if b.description else "설명 없음"
            candidate_context += f"- ID: {b.id} | 제목: {b.title} | 장르: {b.category.name}\n  내용: {desc_preview}\n\n"

        system_prompt = f"""
        너는 사려 깊은 'AI 북 큐레이터'야.
        사용자의 [기분], [난이도], [선호 장르], [추가 요청]을 고려하여, 아래 [후보 도서 목록] 중에서 가장 적절한 책 3권을 골라줘.
        
        [후보 도서 목록]
        {candidate_context}
        
        [제약 사항]
        1. 반드시 [후보 도서 목록]에 있는 책 중에서만 골라야 해. (ID 기준)
        2. 사용자가 [추가 요청]에서 특정 작가를 요청했다면, 해당 작가의 책을 우선적으로 추천해야 해.
        3. 책의 실제 내용(제공된 '내용' 요약)과 작가 정보를 기반하여 구체적인 추천 사유를 작성해줘.
        4. 추천 사유는 한국어로, 따뜻하고 공감 가면서도 전문적인 어조로 작성해.
        
        [응답 형식]
        반드시 아래 JSON 형식으로만 응답해 (마크다운 코드블럭 금지):
        {{
            "recommendations": [
                {{
                    "id": 책ID (숫자),
                    "title": "책제목",
                    "reason": "추천이유 (1~2문장)"
                }}
            ]
        }}
        """
        
        user_prompt = f"""
        사용자 정보:
        - 장르: {genre}
        - 분위기: {mood}
        - 난이도: {difficulty}
        - 추가 요청: {extra_request}
        """
        
        # [Personalization]
        if request.user.is_authenticated:
            liked = list(request.user.liked_books.all().values_list('title', flat=True)[:5])
            if liked:
                user_prompt += f"\n- 사용자가 좋아하는 책: {', '.join(liked)} (스타일 참고용)"

        # LLM 호출
        print(f"[AI] 3. LLM 추론 시작...")
        chat_completion = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={ "type": "json_object" },
            timeout=45.0
        )
        
        # 4. 결과 파싱 및 반환
        ai_data = json.loads(chat_completion.choices[0].message.content)
        recommendations = ai_data.get('recommendations', [])
        
        final_results = []
        seen = set()
        
        # 빠른 조회를 위한 매핑
        book_map = {b.id: b for b in candidate_books}

        for item in recommendations:
            try:
                rec_id = int(item.get('id'))
                if rec_id in book_map and rec_id not in seen:
                    book_obj = book_map[rec_id]
                    serializer = BookListSerializer(book_obj, context={'request': request})
                    data = serializer.data
                    data['recommend_reason'] = item.get('reason')
                    final_results.append(data)
                    seen.add(rec_id)
            except (ValueError, TypeError):
                continue
                
        # [Fallback] 만약 AI 추천 결과가 없으면(매칭 실패 등), 검색 랭킹 1~3위 반환
        if not final_results:
            print("[AI] ⚠️ 매칭 실패 또는 결과 없음, 검색 랭킹 상위 반환")
            for b in candidate_books[:3]:
                serializer = BookListSerializer(b, context={'request': request})
                data = serializer.data
                data['recommend_reason'] = "검색 결과 가장 사용자의 요청과 유사한 도서입니다."
                final_results.append(data)

        return Response(final_results)

    except Exception as e:
        print(f"❌ Error: {e}")
        return Response({"error": str(e)}, status=500)
