# 📕 학습 노트 (Learning Notes)

이 문서는 프로젝트를 진행하면서 새롭게 배우거나 중요하게 다룬 기술적 개념, 설계 결정, 그리고 트러블슈팅 내용을 정리하는 공간입니다.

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

### 2. 데이터 무결성 (Data Integrity) vs 성능 (Performance)
좋아요 개수 등을 처리할 때 **"실시간 계산"** 방식과 **"별도 컬럼 저장(Denormalization)"** 방식 간의 트레이드오프가 존재한다.

**A. 별도 컬럼 저장 방식 (Denormalization)**
- **방법**: `Book` 모델에 `like_count_num`이라는 `WaitgerField`를 만들고, 좋아요가 추가될 때마다 `+1`, 취소될 때마다 `-1` 업데이트.
- **장점**: 조회 속도가 매우 빠름 (단순 숫자 읽기).
- **단점**: **데이터 오염(Correction)** 가능성 있음. (예: 서버 오류로 트랜잭션이 꼬이면 실제 유저는 10명인데 숫자는 12가 될 수 있음). 주기적인 동기화 배치가 필요할 수 있음.

**B. 실시간 계산 방식 (On-demand Calculation) 👉 [현재 채택]**
- **방법**: 요청이 들어올 때마다 `like_users.count()` 쿼리를 날려 DB 로우 수를 직접 센다.
- **장점**: **데이터 무결성 100% 보장**. DB에 있는 실제 관계 데이터를 그대로 세기 때문에 오류 가능성이 'Zero'에 가까움. (Single Source of Truth).
- **단점**: 데이터가 수백만 건일 경우 `count()` 쿼리 비용이 발생할 수 있음.

**결론**:
현재 프로젝트 규모와 안정성을 고려할 때, **데이터 정확성**이 최우선이므로 **실시간 계산(B) 방식**이 적합하다. "좋아요 10개인데 11명한테 눌려있는" 기이한 버그를 원천 차단할 수 있다.

---

## 📅 2025-12-22 (오후): AI 추천 시스템 고도화 (RAG & Prompt Engineering)

### 1. Vector Search와 Fallback 처리
AI 추천 기능 구현 중, 단순 벡터 검색(Vector Search) 결과와 LLM의 최종 필터링 결과가 일치하지 않는 문제가 발생함.
- **현상**: 벡터 DB는 "텍스트 유사도" 기준으로 20개를 반환하지만, LLM은 사용자의 미묘한 뉘앙스(예: \"슬프지 않은 로맨스\")를 고려하여 엉뚱한 책을 고르거나, 매칭에 실패하는 경우가 있음.
- **해결**:
    1. **Context Enrichment**: LLM에게 책 제목만 주는 것이 아니라, **ID, 제목, 카테고리, 설명(요약)** 을 구조화하여 제공. -> *"내용을 읽고 판단하라"*
    2. **ID Matching**: LLM에게 응답으로 **Book ID**를 반환하도록 강제. 제목의 오타나 부제 누락으로 인한 매칭 실패를 100% 방지함.
    3. **정직한 Fallback**: LLM이 조건에 맞는 책을 못 찾으면 억지로 추천하지 않고 비워두게 함. 코드는 결과가 비어있을 경우 검색 스코어 상위 3권을 '기본 추천'으로 반환하도록 하여 서비스 연속성을 보장.

### 2. Prompt Engineering 개선 사례
- **Before**: "이 중에서 골라줘: [책제목1, 책제목2...]"
    - 결과: AI가 제목만 보고 내용을 상상해서 추천하거나(Hallucination), 없는 책을 지어냄.
- **After**: "아래 후보 목록에서 **ID를 기준**으로 선택해. 각 책의 **내용 요약**을 참고해서 추천 사유를 작성해."
    - 결과: 실제 줄거리(Description)에 기반한 구체적이고 설득력 있는 추천 사유 생성 성공.

### 3. 테스트 자동화 (Test Automation)
- REST API 툴(Postman 등)로 일일이 찍어보는 대신, `python requests`를 이용한 테스트 스크립트(`test_ai_recommendation.py`)를 작성.
- **Normal Case** (평범한 요청)와 **Edge Case** (상충되는 요구, 모호한 요구)를 미리 정의해두고, 코드 수정 시마다 일괄 실행하여 로직의 안정성을 빠르게 검증함.

---
