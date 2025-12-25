# 📘 Book Community Backend

## 1. API 명세서 (API Endpoints)
| 구분 | 기능 | Method | URL | 권한 |
| :--- | :--- | :--- | :--- | :--- |
| **계정** | 회원가입 | `POST` | `/dj-rest-auth/registration/` | 누구나 |
| | 로그인 | `POST` | `/dj-rest-auth/login/` | 누구나 |
| | 로그아웃 | `POST` | `/dj-rest-auth/logout/` | 로그인 필수 |
| | 프로필 조회 | `GET` | `/api/v1/accounts/profile/<username>/` | 누구나 |
| | 팔로우/언팔 | `POST` | `/api/v1/accounts/<user_pk>/follow/` | 로그인 필수 |
| | 회원정보 수정/탈퇴 | `PUT/DELETE` | `/api/v1/accounts/update/` | 로그인 필수 |
| | 현재 유저 정보 | `GET` | `/dj-rest-auth/user/` | 로그인 필수 |
| | 비밀번호 변경 | `POST` | `/dj-rest-auth/password/change/` | 로그인 필수 |
| | **알림 읽음 처리** | `POST` | `/api/v1/accounts/notifications/<pk>/read/` | 로그인 필수 |
| | 도서 목록 | `GET` | `/api/v1/books/` | 누구나 |
| | 도서 상세 | `GET` | `/api/v1/books/<book_pk>/` | 누구나 |
| | 도서 좋아요 | `POST` | `/api/v1/books/<book_pk>/likes/` | 로그인 필수 |
| | 카테고리 목록 | `GET` | `/api/v1/books/categories/` | 누구나 |
| | **인기 도서 상위 5** | `GET` | `/api/v1/books/top/` | 누구나 |
| | **추천 도서 (Hero)** | `GET` | `/api/v1/books/featured/` | 누구나 |
| **커뮤니티** | 게시글 목록 | `GET` | `/api/v1/threads/` | 누구나 |
| | 게시글 상세 | `GET` | `/api/v1/threads/<thread_pk>/` | 누구나 |
| | 게시글 작성 | `POST` | `/api/v1/threads/` | 로그인 필수 |
| | 게시글 좋아요 | `POST` | `/api/v1/threads/<thread_pk>/likes/` | 로그인 필수 |
| | 댓글 조회/작성 | `GET/POST` | `/api/v1/threads/<thread_pk>/comments/` | 조회:누구나, 작성:로그인 필수 |
| | 댓글 삭제 | `DELETE` | `/api/v1/threads/comments/<comment_pk>/` | 작성자 한정 |
| | **인기 게시글 상위 5** | `GET` | `/api/v1/threads/top/` | 누구나 |
| | **내가 작성한 스레드** | `GET` | `/api/v1/threads/my/` | 로그인 필수 |
| | **팔로잉 피드** | `GET` | `/api/v1/threads/following/` | 로그인 필수 |
| **AI** | 맞춤 추천 | `POST` | `/api/v1/recommendations/` | 로그인 필수 |

---

## 2. 로그인 및 보안 (Authentication & Security)

### 인증 방식 (Token Authentication)
- **Token 기반 인증**을 사용합니다.
- 로그인 성공 시 서버로부터 `key`를 발급받습니다.
- 이후 **로그인이 필요한 모든 API 요청 헤더**에 토큰을 포함해야 합니다.

**Request Header 예시:**
```http
Authorization: Token 9a8b7c6d5e4f3a2b1c0d...
```

**보안 정책:**
- 비밀번호는 PBKDF2 알고리즘으로 암호화되어 저장됩니다.
- `DEBUG=False` (배포 모드) 시 HTTPS 및 설정된 도메인(`ALLOWED_HOSTS`)에서만 접근 가능합니다.

---

## 3. 데이터 구조 (Data Models & Response)

### 유저 (User) - `UserSerializer`
```json
{
  "id": 1,
  "username": "user1",
  "email": "user1@example.com",
  "followers_count": 10,
  "followings_count": 5,
  "reputation": 150,           // 유저 명성 점수
  "rank": "R2",                // 유저 등급 (R1~R5)
  "is_following": true,      // 현재 로그인한 유저의 팔로우 여부 (true/false)
  "threads": [1, 5],        // 작성한 게시글 ID 리스트
  "comments": [10, 12],      // 작성한 댓글 ID 리스트
  "liked_books": [           // 좋아요 누른 도서 상세 정보 리스트 (변경됨)
    {
        "id": 2,
        "title": "해리포터",
        "cover": "...",
        "author": "J.K. Rowling",
        "category": {
            "id": 1,
            "name": "소설"
        }
    },
    ...
  ],
  "liked_threads": [101],     // 좋아요 누른 게시글 ID 리스트
  "user_badges": [            // 획득한 배지 목록 (NEW)
    {
        "badge": {
            "code": "THREAD_5",
            "name": "소통의 시작",
            "description": "스레드를 5개 이상 작성하여 활발한 소통을 시작했습니다."
        },
        "acquired_at": "2024-12-25T14:30:00Z"
    }
        "acquired_at": "2024-12-25T14:30:00Z"
    }
  ],
  "notifications": [          // 알림 목록 (NEW)
    {
        "id": 1,
        "type": "LEVEL_UP",    // LEVEL_UP or BADGE_ACQUIRED
        "payload": "R2",       // 랭크 코드 or 배지 이름
        "is_read": false,
        "created_at": "2024-12-25T14:30:00Z"
    }
  ]
}
```

### 알림 (Notification) - `NotificationSerializer`
```json
{
  "id": 1,
  "user": 1,
  "type": "BADGE_ACQUIRED", // LEVEL_UP, BADGE_ACQUIRED, GENERIC
  "payload": "소통의 시작",   // 알림 내용 데이터 (랭크코드/배지이름 등)
  "is_read": false,
  "created_at": "..."
}
```

### 카테고리 (Category) - `CategorySerializer`
```json
 {
  "id": 1,
  "name": "소설",
  "books": [1, 2, 3] // 해당 카테고리의 도서 ID 리스트
}
```

### 도서 (Book) - `BookDetailSerializer`
```json
{
  "id": 1,
  "title": "모순",
  "author": "양귀자",
  "cover": "http://image.url/cover.jpg",
  "description": "책 소개글...",
  "isbn13": "97911...",
  "customerReviewRank": 9,
  "category": {
    "id": 2,
    "name": "소설"
  },
  "like_users": [2, 5, 8], // 좋아요 누른 유저 ID 리스트
  "like_count": 3,         // 좋아요 개수
  "is_liked": true,        // 현재 로그인한 유저의 좋아요 여부 (True/False)
  "threads": [101, 105]    // 관련 게시글 ID 리스트
}
```

### 게시글 (Thread) - `ThreadDetailSerializer`
```json
{
  "id": 101,
  "user": { 
    "id": 1,
    "username": "user1" 
  },
  "book": {
    "id": 12,
    "title": "작별하지 않는다",
    "author": "한강",
    "cover": "http://image.url/cover.jpg"
  },
  "title": "이 책 추천합니다",
  "content": "정말 감명 깊게 읽었습니다.",
  "created_at": "2024-05-20T10:00:00Z",
  "updated_at": "2024-05-20T10:00:00Z",
  "like_count": 5,
  "comment_count": 1,
  "comments": [
    {
      "id": 5,
      "user": { 
        "id": 2,
        "username": "user2" 
      },
      "content": "저도 읽어봐야겠네요!",
      "created_at": "2024-05-20T11:00:00Z"
    }
  ],
  "like_users": [1, 3], // 좋아요 누른 유저 ID 리스트
  "is_liked": true      // 현재 로그인한 유저의 좋아요 여부
}
```

### 내가 작성한 스레드 (My Threads - Optimized) - `ThreadSimpleSerializer`
```json
[
  {
    "id": 1,
    "title": "게시글 제목만 포함된 가벼운 리스트",
    "created_at": "2024-05-20T10:00:00Z"
  },
  ...
]
```

### 댓글 (Comment) - `CommentSerializer`
```json
{
  "id": 5,
  "user": { 
    "id": 2,
    "username": "user2" 
  },
  "content": "저도 읽어봐야겠네요!",
  "created_at": "2024-05-20T11:00:00Z",
  "updated_at": "2024-05-20T11:00:00Z",
  "thread": 101
}
```

**💡 프론트엔드 참고 사항:**

#### [게시글(Thread) 관련]
- **데이터 포함:** 게시글 조회(GET) 시 작성자(`user`) 정보와 함께, 연결된 도서의 핵심 정보(`id, title, author, cover`)가 포함되어 내려옵니다.
- **댓글 수:** 목록 및 상세 조회 시 제공되는 `comment_count` 필드를 활용해 댓글 수를 간편하게 표시할 수 있습니다.
- **작성(POST):** 게시글 생성 시 `book` 필드에는 도서의 **ID(숫자)**값만 담아서 요청합니다.
- **마이페이지 목록 조회(GET /my/):** 프로필 페이지 최적화를 위해 본문(`content`)을 제외한 **제목(`title`)과 ID, 날짜**만 반환합니다. 링크 이동용으로 설계되었습니다.

#### [댓글(Comment) 관련]
- **작성 권한:** 로그인 필수(Token 인증)이며, 성공 시 작성된 댓글 데이터가 반환됩니다.
- **삭제 권한:** 댓글 삭제는 **작성자 본인**만 가능합니다.

#### [좋아요(Likes) 관련]
- **적용 대상:** 도서(Books) 및 게시글(Threads) 모두 동일하게 적용됩니다.
- **목록 조회 시:** 목록/상세 조회 시 각 객체에 `is_liked: true/false` 필드가 자동으로 추가됩니다. 이를 통해 별도 로직 없이 하트 UI를 그릴 수 있습니다. (비로그인 시 무조건 `false`)
- **버튼 클릭 시:** 좋아요 토글(`POST`) 요청의 응답으로 `liked` (boolean) 상태뿐만 아니라 갱신된 `count` (integer) 값도 함께 반환됩니다. 이를 사용하여 UI의 숫자를 즉시 업데이트하세요.
- **마이페이지:** 프로필 조회 시 `liked_books` 필드에 도서의 상세 정보(제목, 표지, 카테고리명 등)가 포함되어 내려오므로, 추가 요청 없이 '내가 찜한 도서' 목록을 구현할 수 있습니다.

#### [계정/프로필 관련]
- **필수 정보:** 회원가입 및 수정 시 **이메일(email)은 필수 입력값**입니다.
- **팔로우 여부:** 프로필 조회(`GET`) 시 `is_following` (boolean) 필드가 포함됩니다.
- **랭킹 시스템:** 유저 정보 조회 시 `reputation` (점수)과 `rank` (등급 코드: R1~R5)가 포함됩니다. 이 값들은 **수정 불가(Read-only)**하며, 활동에 따라 서버에서 자동으로 업데이트됩니다.
- **배지 시스템:** `user_badges` 필드에 획득한 배지 목록(`code`, `name` 등)이 포함됩니다. (NEW)
- **알림(Notification):** `notifications` 필드에 알림 목록이 포함됩니다. (레벨업, 배지 획득 등) `payload` 값을 활용하여 알림 팝업을 띄워주세요.

---

## 4. 랭킹 시스템 (Ranking System) - 🏆 NEW
사용자의 활동(글/댓글 작성, 출석)을 **Reputation Point (명성 점수)**로 환산하여, **씨앗(Seed)**에서 **만개한 꽃(Blossom)**으로 성장시키는 게이미피케이션 시스템입니다.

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
서버 내부 로직(`Signal`)에 의해 자동으로 지급되며, 클라이언트가 임의로 수정할 수 없습니다.

| 활동 (Action) | 포인트 | 조건 |
| :--- | :--- | :--- |
| **스레드 작성** | `+10` | 글 작성(`Thread`) 성공 시 |
| **댓글 작성** | `+3` | 댓글(`Comment`) 작성 성공 시 |
| **일일 출석** | `+5` | 매일 00:00 이후 최초 로그인 시 |

---

## 5. 배지 시스템 (Badge System) - 🏅 NEW

사용자의 독서 활동을 디지털 자산으로 남기기 위한 배지 시스템입니다. 조건 달성 시 즉시 수여됩니다.

### 📜 배지 목록 및 획득 조건
| 코드 | 이름 | 획득 조건 |
| :--- | :--- | :--- |
| `THREAD_5` | **소통의 시작** | 게시글(Thread) 5개 작성 시 달성 |
| `ATTENDANCE_10` | **꾸준함의 증명** | 누적 출석 10일 달성 시 |

### 🔍 특징
- **자동 수여**: 조건 만족 시 시스템 알림 없이 즉시 프로필에 반영됩니다.
- **메타 데이터**: 언제 배지를 획득했는지(`acquired_at`) 정보를 포함하여 제공되므로 타임라인 구성이 가능합니다.
- **중복 방지**: 한 번 획득한 배지는 중복 수여되지 않습니다.

---

## 6. AI 맞춤 추천 (AI Recommendation) - **Upgraded 🚀**

**기능**: 사용자의 취향(장르, 분위기, 난이도 등)을 분석하여 **DB 내 도서 중** 최적의 책을 추천합니다.
**Vector Search(RAG) + LLM(Generator)** 하이브리드 방식을 적용하여 환각(Hallucination) 없이 DB에 실제로 존재하는 도서만 정확하게 추천합니다.

**Request (POST):**
```json
{
    "genre": "소설",         // 필수 (자유 텍스트 가능, DB 장르와 유사도 매칭)
    "mood": "힐링",          // 필수 (분위기, 감정 등)
    "difficulty": "가벼운",   // 필수 (난이도)
    "extra_request": "따뜻한 위로가 되는 이야기" // 선택 (추가 제약사항)
}
```

**Response (200 OK):**
- 기존 `Book` 데이터에 `recommend_reason`과 `category_name` 필드가 추가되어 반환됩니다.
```json
[
    {
        "id": 15,
        "title": "어린 왕자",
        "author": "생텍쥐페리",
        "cover": "...",
        "recommend_reason": "순수한 동심으로 돌아가 지친 마음을 위로받을 수 있는 최고의 힐링 도서입니다.",
        "category_name": "소설"
    },
    ... (최대 3권)
]
```

**특이사항:**
- **속도**: 벡터 검색 및 LLM 추론으로 인해 응답까지 약 3~5초 소요될 수 있습니다. (로딩 처리 권장)
- **정확도**: 도서의 **줄거리(Description)** 를 AI가 직접 읽고 추천 사유를 작성하므로 매우 구체적입니다.
- **Fallback**: 조건에 딱 맞는 AI 추천 결과가 없을 경우, 검색 유사도가 가장 높은 상위 3권을 '기본 추천'으로 반환하여 빈 화면을 방지합니다.

---

## 7. 기술 스택 (Tech Stack)

### Backend Framework
- **Django 5.2**: 웹 애플리케이션의 핵심 로직과 ORM을 담당합니다.
- **Django REST Framework (DRF)**: RESTful API 구축을 위한 강력한 툴킷입니다.

### Security & Auth
- **dj-rest-auth & django-allauth**: 회원가입, 로그인, 토큰 발급 및 계정 관리를 안전하게 처리합니다.
- **django-cors-headers**: 프론트엔드와의 안전한 리소스 공유(CORS) 설정을 관리합니다.

### AI & Vector Engine
- **OpenAI API (GPT-4o-mini)**: 자연어 이해 및 추천 사유 생성(Generation)을 담당합니다.
- **ChromaDB**: 도서 텍스트 임베딩을 저장하고 검색하는 **벡터 데이터베이스** 역할을 수행합니다.
- **text-embedding-3-small**: 텍스트를 고차원 벡터로 변환하는 임베딩 모델입니다.

---

## 8. 개발 환경 설정 (Setup & Commands)

### 초기 데이터 설정 (Data Setup)
서버 실행 전, 도서 데이터와 벡터 임베딩을 초기화해야 AI 기능이 정상 동작합니다.

**1. 데이터 로드 (Fixtures)**
기본 도서 및 카테고리 데이터 DB 스키마에 로드
```bash
python manage.py loaddata fixtures/master_data.json
```

**2. 도서 벡터 임베딩 (Embedding)**
DB에 있는 모든 도서 정보를 벡터화하여 ChromaDB에 저장 (약 1~2분 소요)
```bash
python manage.py embed_books
```
*주의: `.env` 파일에 `OPENAI_API_KEY`가 올바르게 설정되어 있어야 합니다.*