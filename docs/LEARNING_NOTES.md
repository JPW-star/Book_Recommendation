# 📕 학습 노트 (Learning Notes)

이 문서는 프로젝트를 진행하면서 새롭게 배우거나 중요하게 다룬 기술적 개념, 설계 결정, 그리고 트러블슈팅 내용을 정리하는 공간입니다.

> 2026-12 리팩토링(`figure/refactor`) 이후 위치를 `Back/MDs/`에서 `docs/`로 옮겼습니다. 아래 기록은 당시 코드 기준이며, 지금 코드와 달라진 부분은 각 절 끝의 "리팩토링 이후" 메모에 적었습니다. 현재 설계는 [`REFACTOR_SPEC.md`](REFACTOR_SPEC.md)를 기준으로 봅니다.

---

## 📅 2025-12-22: Django Serialize & Data Integrity

### 1. 직렬화(Serialization)와 필드 확장
기본 모델에 없는 데이터를 API 응답에 포함해야 할 때, `Serializer`를 확장하여 처리한다.

**상황**:
- `Book` 모델에는 `title`, `author` 등의 필드만 존재.
- 하지만 프론트엔드 목록 화면에서는 **'현재 로그인한 유저가 좋아요를 눌렀는지(`is_liked`)'**와 **'총 좋아요 개수(`like_count`)'**가 필요함.

**해결**:
- **`is_liked`**: `SerializerMethodField`를 사용하여 구현. `context={'request': request}`를 통해 현재 유저 정보를 받아와 DB와 대조하여 `True/False` 반환.
- **`like_count`**: 별도 필드 정의 없이 `source='like_users.count'` 옵션을 사용하여 `ManyToMany` 필드의 개수를 즉석에서 계산하여 반환.

```python
class BookListSerializer(serializers.ModelSerializer):
    # 1. 유저별 동적 데이터 (메서드로 계산)
    is_liked = serializers.SerializerMethodField()
    # 2. 모델 관계를 통한 집계 데이터 (Source 옵션)
    like_count = serializers.IntegerField(source='like_users.count', read_only=True)

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.like_users.filter(pk=user.pk).exists()
        return False
```

> 리팩토링 이후
> - 도서 좋아요(`like_users`)는 없어졌습니다. '관심 도서'는 서재(`ShelfEntry`)의 `WISH` 상태로 통합했고, 좋아요는 스레드에만 남아 있습니다.
> - 위 방식은 목록의 책마다 `count()`와 `exists()` 쿼리가 따로 나가는 N+1 문제가 있었습니다. 페이지네이션 없이 1만 권을 돌려주던 `/books/`가 9천 번이 넘는 쿼리를 날리던 원인 중 하나입니다.
> - 지금은 selector에서 `annotate`로 한 번에 계산합니다. 예를 들어 스레드 목록의 `is_liked`는 `Exists(...)`, 도서의 별점 평균·서재 수·스레드 수는 `books.selectors.with_book_stats()`의 서브쿼리로 붙입니다. 목록 API는 데이터 양과 상관없이 쿼리 수가 일정해야 하고, 테스트에서 `django_assert_max_num_queries`로 확인합니다.

### 2. 데이터 무결성 (Data Integrity) vs 성능 (Performance)
좋아요 개수 등을 처리할 때 **"실시간 계산"** 방식과 **"별도 컬럼 저장(Denormalization)"** 방식 간의 트레이드오프가 존재한다.

**A. 별도 컬럼 저장 방식 (Denormalization)**
- **방법**: `Book` 모델에 `like_count_num`이라는 `IntegerField`를 만들고, 좋아요가 추가될 때마다 `+1`, 취소될 때마다 `-1` 업데이트.
- **장점**: 조회 속도가 매우 빠름 (단순 숫자 읽기).
- **단점**: **데이터 오염(Corruption)** 가능성 있음. (예: 서버 오류로 트랜잭션이 꼬이면 실제 유저는 10명인데 숫자는 12가 될 수 있음). 주기적인 동기화 배치가 필요할 수 있음.

**B. 실시간 계산 방식 (On-demand Calculation) 👉 [현재 채택]**
- **방법**: 요청이 들어올 때마다 `like_users.count()` 쿼리를 날려 DB 로우 수를 직접 센다.
- **장점**: **데이터 무결성 100% 보장**. DB에 있는 실제 관계 데이터를 그대로 세기 때문에 오류 가능성이 'Zero'에 가까움. (Single Source of Truth).
- **단점**: 데이터가 수백만 건일 경우 `count()` 쿼리 비용이 발생할 수 있음.

**결론**:
현재 프로젝트 규모와 안정성을 고려할 때, **데이터 정확성**이 최우선이므로 **실시간 계산(B) 방식**이 적합하다. "좋아요 10개인데 11명한테 눌려있는" 기이한 버그를 원천 차단할 수 있다.

> 리팩토링 이후
> - 좋아요 수, 댓글 수, 별점 평균 같은 집계는 여전히 B 방식(관계 데이터를 세기)입니다. 다만 행마다 `count()`를 부르지 않고 목록 쿼리 안에서 서브쿼리 annotate로 셉니다. 서브쿼리 `COUNT`는 `core.db.SubqueryCount`를 쓰고, 별점 서브쿼리가 빨라지도록 `ShelfEntry(book, rating)` 인덱스를 추가했습니다.
> - 저장해 두는 숫자는 평판 점수(`User.reputation`)와 출석 수(`attendance_count`)뿐입니다. 이 값들은 A 방식의 단점을 피하려고 `ReputationEvent` 원장을 근거로 두고, `F()` 식으로 원자적으로 더하고 빼며, 같은 대상에 두 번 지급하지 못하도록 `(user, kind, object_id)` 유니크 제약을 겁니다.

---

## 📅 2025-12-22 (오후): AI 추천 시스템 고도화 (RAG & Prompt Engineering)

### 1. Vector Search와 Fallback 처리
AI 추천 기능 구현 중, 단순 벡터 검색(Vector Search) 결과와 LLM의 최종 필터링 결과가 일치하지 않는 문제가 발생함.
- **현상**: 벡터 DB는 "텍스트 유사도" 기준으로 20개를 반환하지만, LLM은 사용자의 미묘한 뉘앙스(예: "슬프지 않은 로맨스")를 고려하여 엉뚱한 책을 고르거나, 매칭에 실패하는 경우가 있음.
- **해결**:
    1. **Context Enrichment**: LLM에게 책 제목만 주는 것이 아니라, **ID, 제목, 카테고리, 설명(요약)** 을 구조화하여 제공. -> *"내용을 읽고 판단하라"*
    2. **ID Matching**: LLM에게 응답으로 **Book ID**를 반환하도록 강제. 제목의 오타나 부제 누락으로 인한 매칭 실패를 100% 방지함.
    3. **정직한 Fallback**: LLM이 조건에 맞는 책을 못 찾으면 억지로 추천하지 않고 비워두게 함. 코드는 결과가 비어있을 경우 검색 스코어 상위 3권을 '기본 추천'으로 반환하도록 하여 서비스 연속성을 보장.

> 리팩토링 이후
> - Context Enrichment와 ID Matching은 그대로 이어받았습니다. 후보는 프롬프트의 `<candidates>` 블록에 JSON으로 들어가고(`<`, `>`는 이스케이프), 답은 pydantic 스키마로 구조화 출력을 받습니다. 후보에 없는 id는 버립니다(`whitelist_picks`).
> - 예전 폴백은 "검색 상위 3권"이라 검색 결과가 없으면 함께 비었습니다. 벡터 DB가 비어 있으면 질의 확장, 임베딩, 선택 API를 모두 호출한 뒤 빈 목록을 200으로 돌려줬고, 키가 없거나 예외가 나면 예외 문자열이 담긴 500이었습니다. 지금은 유료 호출 전에 키, 컬렉션, 임베딩 모델 일치를 먼저 확인하고, 어떤 실패든 200 폴백으로 끝나며 예외 내용은 로그에만 남깁니다.
> - 폴백도 바뀌었습니다. 검색 스코어 상위 대신 같은 카테고리의 인기 도서(popularity, 알라딘 평점 순)로 채우고, 카테고리에서 3권이 안 되면 전체 인기순으로 넓힙니다. AI가 1~2권만 골랐으면 나머지만 채웁니다. 응답의 `source`가 `FALLBACK`이 되고 `fallback_reason`(`not_configured`, `unavailable`, `no_candidates`, `partial`)으로 이유를 알려 줍니다.
> - 후보에서 이미 서재에 있거나 스레드를 쓴 책, 👎 피드백한 책과 그 판본을 미리 뺍니다.

### 2. Prompt Engineering 개선 사례
- **Before**: "이 중에서 골라줘: [책제목1, 책제목2...]"
    - 결과: AI가 제목만 보고 내용을 상상해서 추천하거나(Hallucination), 없는 책을 지어냄.
- **After**: "아래 후보 목록에서 **ID를 기준**으로 선택해. 각 책의 **내용 요약**을 참고해서 추천 사유를 작성해."
    - 결과: 실제 줄거리(Description)에 기반한 구체적이고 설득력 있는 추천 사유 생성 성공.

> 리팩토링 이후
> - 프롬프트는 `recommendations/prompts/`(`expansion.py`, `curator.py`)로 옮겼고 각각 `PROMPT_VERSION`을 가집니다. 추천 기록(`RecommendationLog.prompt_version`)에 어느 버전으로 만든 추천인지 남습니다.
> - 사용자 입력(추가 요청)은 지시문이 아니라 `<request>` 데이터 블록으로만 넣어 프롬프트 인젝션을 막습니다.

### 3. 테스트 자동화 (Test Automation)
- REST API 툴(Postman 등)로 일일이 찍어보는 대신, `python requests`를 이용한 테스트 스크립트(`test_ai_recommendation.py`)를 작성.
- **Normal Case** (평범한 요청)와 **Edge Case** (상충되는 요구, 모호한 요구)를 미리 정의해두고, 코드 수정 시마다 일괄 실행하여 로직의 안정성을 빠르게 검증함.

> 리팩토링 이후
> - 실제 서버와 OpenAI를 호출하던 `test_ai_recommendation.py`(`TESTs/`)는 삭제했습니다.
> - 지금은 pytest로 돌리고, `recommendations/tests/fakes.py`의 `FakeLLM`, `FakeEmbedder`와 테스트마다 새로 만드는 임시 Chroma 컬렉션을 씁니다. 네트워크 없이 정상 추천, 후보 밖 id, 파싱 실패, 타임아웃, 키 없음 같은 경우를 모두 재현할 수 있고 CI에서도 돕니다.

---
