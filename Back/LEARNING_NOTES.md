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
