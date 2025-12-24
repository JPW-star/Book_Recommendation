# 🏆 User Ranking System (지혜의 정원)

사용자의 활동(글/댓글 작성, 출석)을 **Reputation Point (명성 점수)**로 환산하여, **씨앗(Seed)**에서 **만개한 꽃(Blossom)**으로 성장시키는 게이미피케이션 시스템입니다.

---

## 1. 랭크 및 포인트 정책 (Policy)

### 🏅 등급 체계 (Ranks)
총 5단계의 등급이 존재하며, 누적 포인트에 따라 자동 승급됩니다.

| 코드 | 랭크 이름 | 필요 포인트 (Threshold) | 비고 |
| :--- | :--- | :--- | :--- |
| `R1` | **씨앗 (Seed)** | 0 ~ 49 pts | 기본 등급 |
| `R2` | **새싹 (Sprout)** | 50 ~ 199 pts | |
| `R3` | **잎새 (Leaf)** | 200 ~ 499 pts | |
| `R4` | **꽃봉오리 (Bud)** | 500 ~ 999 pts | |
| `R5` | **꽃 (Blossom)** | 1000+ pts | 최고 등급 |

### 💎 포인트 획득 규칙 (Scoring)
| 활동 (Action) | 포인트 | 조건 | 로직 위치 |
| :--- | :--- | :--- | :--- |
| **스레드 작성** | `+10` | 글 작성(`Thread`) 성공 시 | `accounts/signals.py` |
| **댓글 작성** | `+3` | 댓글(`Comment`) 작성 성공 시 | `accounts/signals.py` |
| **일일 출석** | `+5` | 매일 00:00 이후 최초 로그인 시 | `accounts/signals.py` |

---

## 2. 데이터 모델 (Data Model)

### User Model (`accounts.User`)
기존 User 모델에 랭킹 관련 필드가 추가되었습니다.
```python
class User(AbstractUser):
    # ...
    reputation = models.IntegerField(default=0)  # 누적 점수
    rank = models.CharField(choices=Rank.choices, default='R1') # 현재 등급 코드
    last_attendance_date = models.DateField(null=True) # 마지막 출석일 (중복 지급 방지용)
```

### Notification Model (`accounts.Notification`)
랭크 승급 등 중요 이벤트 발생 시 알림이 생성됩니다.
```python
class Notification(models.Model):
    class Type:
        LEVEL_UP = 'LEVEL_UP'
        GENERIC = 'GENERIC'
        
    user = models.ForeignKey(...)
    type = models.CharField(...)    # 알림 타입
    payload = models.CharField(...) # 데이터 키값 (예: 'R2', 'BADGE_DETECTIVE')
    is_read = models.BooleanField(default=False)
```

---

## 3. 프론트엔드 연동 가이드 (Integration)

### 📌 사용자 정보 조회
유저 프로필 조회 시, 현재 점수와 랭크 코드가 반환됩니다.
- **API**: `GET /dj-rest-auth/user/` (또는 프로필 조회 API)
- **Response**:
  ```json
  {
      "username": "User1",
      "reputation": 55,
      "rank": "R2",  // 프론트에서 'R2' -> '새싹' 매핑 및 아이콘 표시 필요
      ...
  }
  ```

### 📌 레벨업 알림 처리 (UX Flow)
글 작성(`POST`) 성공 직후, 아래 두 API를 병렬 호출하여 UI를 갱신하는 것을 권장합니다.

1.  **유저 정보 갱신**: `GET /dj-rest-auth/user/` -> 경험치 바 업데이트.
2.  **알림 확인**: `GET /api/v1/accounts/notifications/unread/` (구현 예정)
    - 응답에 `type: 'LEVEL_UP'`, `payload: 'R3'`가 있다면?
    - **🎉 "축하합니다! 잎새 등급이 되셨습니다!" 모달 띄우기**

### 📌 출석 체크 처리
로그인 성공 직후 `User` 정보를 확인하여 토스트 메시지를 띄웁니다.
- 로직: 로그인 응답 받은 직후, 로컬 스토리지의 `last_attendance_date`와 비교하거나, 별도 플래그 확인.
- (Tip: 백엔드에서 포인트가 올랐다면 `reputation`이 증가해 있을 것임)
