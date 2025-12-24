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
        
        # [Step 1: Query Expansion]
        # 사용자 질문이 짧거나 모호할 경우(여기서는 30자 미만 등), LLM으로 맥락을 풍부하게 확장
        base_query = f"{genre} 장르의 {mood} 분위기 책. {extra_request}"
        final_query_text = base_query

        if len(extra_request.strip()) < 30:
            print("[AI] 💡 쿼리가 짧아 확장을 시도합니다...")
            try:
                expansion_prompt = (
                    f"사용자가 '{genre}' 장르, '{mood}' 분위기의 책을 찾고 있습니다. "
                    f"사용자의 추가 요청: '{extra_request}'\n"
                    "이 정보를 바탕으로, 해당 책이 가질 법한 구체적인 줄거리, 문체, 핵심 테마를 상상하여 "
                    "도서 검색 시스템이 잘 이해할 수 있는 3문장 정도의 상세 설명(Description)을 작성해줘."
                )
                
                expansion_res = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a helpful book curator."},
                        {"role": "user", "content": expansion_prompt}
                    ],
                    timeout=5.0
                )
                expanded_context = expansion_res.choices[0].message.content
                final_query_text = f"{base_query}\n\n[Expanded Context]\n{expanded_context}"
                print(f"[AI] 확장된 쿼리 내용: {expanded_context[:60]}...")
            except Exception as e:
                print(f"[AI] ⚠️ 쿼리 확장 실패, 기본 쿼리 사용: {e}")

        # 2-2. 질문 임베딩 생성
        emb_response = client.embeddings.create(
            input=final_query_text,
            model="text-embedding-3-small"
        )
        query_vector = emb_response.data[0].embedding
        
        # 2-3. ChromaDB 검색
        persist_directory = os.path.join(settings.BASE_DIR, 'vector_storage')
        chroma_client = chromadb.PersistentClient(path=persist_directory)
        collection = chroma_client.get_or_create_collection(name="books_v1")
        
        # [Step 2: Category Filter]
        # 사용자가 선택한 장르 내에서만 검색되도록 where 필터 적용
        # (예: genre="소설" 이면 metadata={'category': '소설'} 인 것만 검색)
        where_filter = {}
        if genre and genre != "전체":
            where_filter = {"category": genre}

        # Top 50 검색
        search_results = collection.query(
            query_embeddings=[query_vector],
            n_results=50,
            where=where_filter if where_filter else None
        )
        
        # [Fallback Logic] 제거: 엄격한 필터링 유지를 위해 제거함
        # if len(search_results['ids'][0]) < 5 and where_filter: ...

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
            candidate_context += f"- ID: {b.id} | 제목: {b.title} | 작가: {b.author} | 장르: {b.category.name}\n  내용: {desc_preview}\n\n"

        system_prompt = f"""
        너는 20년 경력의 베테랑 서점 지배인이자 'AI 북 큐레이터'이다.
        단순히 책 내용을 요약하는 것을 넘어, 책이 가진 고유한 정서와 미학을 사용자의 상황에 맞게 연결해주는 것이 너의 역할이다.

        [후보 도서 목록]
        {candidate_context}

        [지시 사항]
        1. 먼저 사용자의 요청(기분, 난이도, 장르)을 깊이 있게 분석해라.
        2. 제공된 [후보 도서 목록]을 하나씩 검토하여 사용자 요청과 가장 '결'이 맞는 3권을 선정해라.
        3. 추천 사유는 책의 줄거리 나열이 아니라, "왜 이 책이 사용자에게 필요한가?"에 대한 통찰을 담아라.
           - 네가 잘 아는 유명 작가라면 그 작가의 특징(문체, 명성)을 언급하여 신뢰도를 높여라.
           - 작가가 생소하거나 이름이 특이하여 문장에 녹이기 어색하다면(예: '도대체'), 억지로 이름을 넣지 말고 책 내용에 집중해라.
        4. 어조는 신뢰감 있는 평론가의 어투(평어체, '~이다', '~한다')로 간결하고 명확하게 작성해라.

        [추천 사유 예시]
        예시 1: "이 책은 [작가명] 특유의 문체가 돋보이는 작품이다. 차가운 도시 속에서 잊고 지낸 온기를 되찾고 싶은 독자에게, 작가의 시선은 소란스럽지 않은 위로를 건넨다."
        예시 2: "SF계의 주목받는 신예 [작가명]이 그려낸 이 세계는 단순히 기술적 상상을 넘어 인간 본성에 묵직한 질문을 던진다. 000을 좋아하는 독자라면 놓칠 수 없는 수작이다."

        [제약 사항 - 매우 중요!]
        - 반드시 제공된 [후보 도서 목록]의 ID와 제목만 사용해야 한다. 목록에 없는 책을 절대 창조(Hallucination)하지 마라.
        - 목록에 있는 책 중에서만 골라야 하며, ID를 정확히 매칭해라.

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
            model="gpt-4o-mini",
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
                    
                    # [Custom Data Injection] 시리얼라이저 수정 없이 필요한 데이터 주입
                    data['recommend_reason'] = item.get('reason')
                    data['category_name'] = book_obj.category.name 
                    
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

        # Response 생성 및 헤더 추가
        response = Response(final_results)
        # 헤더에는 한글이나 줄바꿈이 들어가면 안되므로, 간단히 처리하거나 base64 인코딩 등을 해야하나, 
        # 여기선 테스트용이므로 앞부분만 영문으로 넣거나 함. 하지만 유저가 쿼리를 보고싶어하므로..
        # 헤더에는 ASCII만 가능. encode/decode 처리 필요.
        # 편의상 'Expanded' 여부만 체크하거나, body에 넣는게 낫지만 API 유지해야함.
        # 여기서는 print로 이미 출력했으므로, 테스트 코드에서 로그를 보면 좋겠지만...
        # 'X-Expanded-Context' 헤더에 URL 인코딩해서 넣어보겠음.
        from urllib.parse import quote
        if '[Expanded Context]' in final_query_text:
             response['X-Expanded-Query'] = quote(final_query_text.encode('utf-8'))
        
        return response

    except Exception as e:
        print(f"❌ Error: {e}")
        return Response({"error": str(e)}, status=500)
