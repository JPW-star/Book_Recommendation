# 리팩토링 명세서 (figure/refactor)

> 이 문서는 백엔드·프론트엔드 리팩토링의 **단일 기준(contract)** 입니다.
> 구현 중 명세와 다르게 가야 할 이유가 생기면 코드를 바꾸기 전에 이 문서를 먼저 수정합니다.

## 0. 결정 사항

| 항목 | 결정 |
|---|---|
| 인증 | simplejwt 기반 JWT. access 토큰(15분)은 응답 body로 받아 **프론트 메모리에만** 보관하고, refresh 토큰(7일)은 **httpOnly 쿠키**로 둔다. refresh는 회전하고, 회전·로그아웃 시 블랙리스트에 넣는다. dj-rest-auth와 allauth는 제거한다. |
| 구글 로그인 | Google Identity Services의 **ID 토큰(credential)** 을 서버에서 `google.oauth2.id_token.verify_oauth2_token`으로 검증한다. client secret은 쓰지 않는다. `sub`로 계정을 식별하고, `email_verified`가 필수다. |
| 마이그레이션 | 모든 앱을 `0001_initial`부터 새로 만든다. 로컬 DB는 지우고 다시 만든다. |
| 디자인 | 기존 garden(초록·웜톤) 팔레트를 유지하고 디자인 토큰(CSS 변수)으로 정리한다. |
| 신규 기능 | 독서 서재와 별점, 알림 센터와 소셜 강화, AI 고도화, 관리자 모더레이션 |
| 도서 좋아요 | **폐지하고 서재(Shelf)로 통합**한다. '관심 도서'는 서재의 `WISH` 상태다. 스레드 좋아요는 유지한다. |

## 1. 백엔드 구조

```
Back/
  manage.py
  requirements.in / requirements.txt (pip-compile 결과 또는 직접 핀) / requirements-dev.txt
  pyproject.toml            # ruff, pytest 설정
  config/                   # (기존 book_system 이름 변경)
    settings/{base,dev,test,prod}.py
    urls.py  wsgi.py  asgi.py
  core/                     # 공통: pagination, permissions, exceptions, throttles, utils, test factories
  accounts/                 # User, Follow, 인증(JWT/구글), 프로필, 랭킹
  books/                    # Category, Book, ShelfEntry(서재+별점), import_books/seed_demo 커맨드
  threads/                  # Thread, ThreadLike, Comment
  moderation/               # Report, 관리자 처리
  gamification/             # Badge, UserBadge, ReputationEvent, Attendance (기존 badges 대체)
  notifications/            # Notification
  recommendations/          # AI 추천 (services/clients/retrieval/prompts), 로그, 피드백
  fixtures/master_data.json # 원본 도서 데이터 (import_books 입력)
```

### 1.1 설정 원칙
- `DJANGO_SETTINGS_MODULE` 기본값은 `config.settings.dev`이고, pytest는 `config.settings.test`를 쓴다.
- `base.py`: 필수 환경변수가 없으면 `ImproperlyConfigured`를 낸다(prod 한정). dev에서는 안전한 기본값을 쓰되 `DEBUG=True`는 dev.py에서만 켠다.
- REST_FRAMEWORK
  - `DEFAULT_AUTHENTICATION_CLASSES`: `rest_framework_simplejwt.authentication.JWTAuthentication`. 세션 인증은 admin 전용으로 Django 기본을 유지한다.
  - `DEFAULT_PERMISSION_CLASSES`: `IsAuthenticatedOrReadOnly`
  - `DEFAULT_PAGINATION_CLASS`: `core.pagination.StandardPagination` (page_size 20, `?page_size=` 최대 100)
  - `DEFAULT_THROTTLE_RATES`: anon `60/min`, user `120/min`, login `10/min`, login_failure `10/hour`(아이디별 로그인 실패, §4.2), register `5/hour`, ai `20/hour`
  - `NUM_PROXIES`: 환경변수 `DJANGO_NUM_PROXIES`(기본 0). 스로틀은 클라이언트 IP로 키를 만든다. 0이면 `REMOTE_ADDR`만 쓰고 `X-Forwarded-For`는 무시한다(클라이언트가 위조할 수 있으므로). 배포 시 `X-Forwarded-For`를 덧붙이는 신뢰할 수 있는 프록시 수를 넣는다(nginx 한 대면 1). 실제보다 크게 잡으면 위조된 주소를 믿게 된다.
  - `EXCEPTION_HANDLER`: `core.exceptions.handler`
  - `DEFAULT_SCHEMA_CLASS`: drf-spectacular. Swagger는 dev에서만 연다.
- SIMPLE_JWT: ACCESS 15분, REFRESH 7일, `ROTATE_REFRESH_TOKENS=True`, `BLACKLIST_AFTER_ROTATION=True`, `rest_framework_simplejwt.token_blacklist`를 설치한다.
- refresh 쿠키: 이름 `refresh_token`, `HttpOnly`, `SameSite=Lax`, `Secure`(prod만), `Path=/api/v1/auth/`
  - **배포 주의**: `SameSite=Lax`이므로 프론트와 API는 같은 사이트(same-site)로 서비스해야 한다. 운영에서는 리버스 프록시로 한 도메인 아래에 둔다(예: `https://example.com/`은 프론트, `https://example.com/api/`는 Django). 다른 사이트에서 API를 부르면 refresh 쿠키가 전송되지 않아 새로고침 후 로그인이 풀린다.
  - refresh 회전의 유예 창(§4.2)은 Django 캐시에 저장된다. 워커 프로세스가 여럿이면 공유 캐시(Redis/Memcached)를 써야 한다. 기본 LocMemCache에서는 다른 워커로 간 중복 요청이 401(쿠키 유지)이 될 뿐이다.
- CORS: dev는 `http://localhost:5173`, `http://127.0.0.1:5173`을 허용하고 `CORS_ALLOW_CREDENTIALS=True`로 둔다. 프론트는 dev에서 Vite 프록시를 쓰므로 같은 오리진이다.
- 로깅: `print` 사용 금지. `logging.getLogger(__name__)`만 쓴다.
- `TIME_ZONE=Asia/Seoul`. 날짜 계산에는 `timezone.localdate()`를 쓴다.
- AI 설정: `AI_OPENAI_API_KEY`, `AI_OPENAI_BASE_URL`, `AI_CHAT_MODEL=gpt-4o-mini`, `AI_EMBEDDING_MODEL=text-embedding-3-small`, `AI_VECTOR_DIR=BASE_DIR/vector_storage`, `AI_COLLECTION=books_v2`, `AI_TIMEOUT=20`, `AI_MAX_RETRIES=1`, `AI_CANDIDATES=20`

### 1.2 공통 규약
- **목록 응답**: `{"count": n, "next": url|null, "previous": url|null, "results": [...]}`
- **에러 응답**: `{"code": "validation_error"|"not_authenticated"|"permission_denied"|"not_found"|"throttled"|"conflict"|"server_error"|..., "message": "사람이 읽을 한국어 메시지", "details": {필드: [메시지]} | null}`. 500 응답에 예외 문자열을 넣지 않는다.
- **부분 수정은 PATCH**로 한다. 삭제는 `204`이고 body가 없다.
- 클라이언트가 보내는 id(쿼리 `?book=`·`?category=`, 본문 `book`·`category`·`target_id`·`book_id`·`favorite_category_ids`)는 `1 ~ 2^63-1` 범위만 받는다(`core.fields.IdField`·`IdRelatedField`). 범위 밖은 DB 조회 전에 400 `validation_error`다(SQLite에서 FK 필터가 `OverflowError` 500을 내던 문제).
- 본문 JSON을 해석할 수 없으면 400 `parse_error` "요청 본문을 해석할 수 없습니다."이다. 파서 내부 문구(영문)나 클라이언트가 보낸 media type은 메시지에 넣지 않는다.
- 남의 리소스를 수정·삭제하려 하면 `403`을 준다. 숨김 처리된 리소스를 일반 사용자가 조회하면 `404`를 준다.
- 날짜·시간은 ISO 8601이다(`created_at` 등).
- 쿼리 성능: 목록 API는 `select_related`/`prefetch_related`와 `annotate(Count, Exists)`를 써서 **목록 길이와 무관한 고정 쿼리 수**여야 한다. 테스트에서 `django_assert_max_num_queries`로 검증한다.
- 시그널 대신 **서비스 함수를 명시적으로 호출**한다. 상태 변경은 `transaction.atomic`으로 감싸고, 카운터는 `F()`로 갱신한다.

## 2. 데이터 모델

> 필드명은 snake_case를 쓴다. `created_at = auto_now_add`, `updated_at = auto_now`. 모든 모델에 `__str__`과 admin을 등록한다.

### accounts
```
User(AbstractUser)
  email            EmailField (대소문자 무시 unique: UniqueConstraint(Lower('email')))
  bio              CharField(300, blank)
  google_sub       CharField(64, unique, null)        # 구글 계정 연결
  reputation       PositiveIntegerField(default 0)
  rank             CharField(choices R1..R5, default R1)
  favorite_categories  M2M books.Category (blank)     # AI 콜드스타트
  # 출석은 gamification.Attendance 로 이동 (attendance_count는 annotate 또는 캐시 필드 attendance_count)
  attendance_count PositiveIntegerField(default 0)
Follow
  follower FK User(related_name='following_rels'), following FK User(related_name='follower_rels'), created_at
  UniqueConstraint(follower, following), CheckConstraint(follower != following)
```
랭크 기준은 기존 값을 유지한다: R1 0점, R2 50점, R3 200점, R4 500점, R5 1000점. 표시명은 씨앗/새싹/잎새/꽃봉오리/꽃이다.

### books
```
Category
  name CharField(50, unique), slug SlugField(unique, allow_unicode), order PositiveSmallInteger
Book
  title CharField(300), subtitle CharField(300, blank), author CharField(300), publisher CharField(100)
  description TextField(blank), isbn13 CharField(13, unique), cover URLField(500)
  pubdate DateField(null), customer_review_rank PositiveSmallInteger(0~10, 알라딘 평점)
  category FK Category(on_delete=PROTECT, related_name='books')
  is_featured BooleanField(default False, db_index)
  created_at
  Meta.indexes: title, author, (category, -customer_review_rank), pubdate
ShelfEntry   # 서재 + 별점
  user FK User(related_name='shelf'), book FK Book(related_name='shelf_entries')
  status CharField(WISH 읽고 싶은 | READING 읽는 중 | READ 다 읽음)
  rating PositiveSmallInteger(1~5, null)   # CheckConstraint 1..5
  started_at DateField(null), finished_at DateField(null)
  created_at, updated_at
  UniqueConstraint(user, book); index (user, status, -updated_at)
```
- 도서 집계값 `rating_avg`(소수 1자리)와 `rating_count`는 ShelfEntry.rating을 annotate해서 얻는다.
- `popularity` = threads_count×3 + shelf_count + rating_count×2 (목록 `ordering=-popularity`)

### threads
```
Thread
  user FK User(related_name='threads'), book FK Book(related_name='threads', PROTECT)
  title CharField(200), content TextField, read_date DateField(null)
  is_hidden BooleanField(default False)     # 모더레이션
  created_at, updated_at;  Meta.ordering = ['-created_at']; index (book, -created_at), (user, -created_at)
ThreadLike
  user FK, thread FK(related_name='likes'), created_at; UniqueConstraint(user, thread)
Comment
  thread FK(related_name='comments'), user FK, content TextField(max 1000 검증), is_hidden, created_at, updated_at
  Meta.ordering = ['created_at']
```

### moderation
```
Report
  reporter FK User, thread FK Thread(null), comment FK Comment(null)   # 정확히 하나만 (CheckConstraint)
  reason CharField(SPAM | ABUSE | SPOILER | INAPPROPRIATE | OTHER), detail CharField(500, blank)
  status CharField(PENDING | RESOLVED | DISMISSED, default PENDING), resolved_by FK User(null), resolved_at(null)
  created_at
  UniqueConstraint(reporter, thread) / (reporter, comment) (각각 condition 사용)
```

### gamification
```
Badge
  code CharField(50, unique), name, description, icon CharField(20)  # 이모지
  rule CharField(choices), threshold PositiveIntegerField
UserBadge
  user FK, badge FK, acquired_at; UniqueConstraint(user, badge)
ReputationEvent      # 점수 원장(중복 지급 방지·회수용)
  user FK, kind CharField(THREAD | COMMENT | ATTENDANCE | LIKE_RECEIVED), object_id PositiveBigInteger(null)
  points IntegerField, created_at
  UniqueConstraint(user, kind, object_id)  # 같은 대상으로 두 번 지급 불가
Attendance
  user FK, date DateField; UniqueConstraint(user, date)
```
점수 규칙: 스레드 작성 +10, 댓글 작성 +3, 출석(KST 하루 1회) +5, 내 스레드가 좋아요를 받으면 +1(본인 좋아요 제외). **삭제하거나 좋아요를 취소하면 해당 이벤트를 지우고 점수를 회수한다.**

기본 배지(데이터 마이그레이션으로 생성):
| code | 이름 | rule | threshold | icon |
|---|---|---|---|---|
| FIRST_THREAD | 첫 기록 | THREAD_COUNT | 1 | ✍️ |
| THREAD_5 | 소통의 시작 | THREAD_COUNT | 5 | 💬 |
| ATTENDANCE_10 | 꾸준함의 증명 | ATTENDANCE_COUNT | 10 | 📅 |
| READ_10 | 열 권의 여정 | READ_COUNT | 10 | 📚 |
| REVIEWER_5 | 별점 감별사 | RATING_COUNT | 5 | ⭐ |
| FOLLOWER_10 | 작은 정원사 | FOLLOWER_COUNT | 10 | 🌱 |
| COMMENT_20 | 수다쟁이 | COMMENT_COUNT | 20 | 🗨️ |

### notifications
```
Notification
  recipient FK User(related_name='notifications'), actor FK User(null)
  type CharField(FOLLOW | THREAD_LIKE | THREAD_COMMENT | LEVEL_UP | BADGE_ACQUIRED | CONTENT_HIDDEN)
  thread FK Thread(null, SET_NULL), comment FK Comment(null, SET_NULL)
  payload JSONField(default dict)   # LEVEL_UP: {"rank": "R2"}, BADGE_ACQUIRED: {"badge": "THREAD_5", "name": "소통의 시작", "icon": "💬"}, CONTENT_HIDDEN: {"target_type": "thread"|"comment"}
  is_read BooleanField(default False), created_at
  Meta.ordering = ['-created_at']; index (recipient, is_read, -created_at)
```
자기 행동으로는 자신에게 알림을 만들지 않는다.

### recommendations
```
RecommendationLog
  user FK, params JSONField, expanded_query TextField(blank), source CharField(AI | FALLBACK)
  book_ids JSONField(list[int]), reasons JSONField(dict[str,str]), latency_ms PositiveInteger
  prompt_version CharField(20), created_at
RecommendationFeedback
  log FK RecommendationLog(related_name='feedback'), user FK, book FK Book, value SmallInteger(+1/-1), created_at
  UniqueConstraint(log, book, user)
```

## 3. 서비스 계층 (앱 간 호출 지점)

다른 앱은 아래 함수만 호출한다. 시그널은 쓰지 않는다(예외: 없음).

```python
# gamification/services.py
def award(user, kind: str, object_id: int | None, points: int) -> None      # 원장 기록 + F() 가산 + 랭크/배지 재계산
def revoke(user, kind: str, object_id: int | None) -> None                    # 원장 삭제 + 점수 회수 (랭크는 내려가지 않음)
def record_attendance(user) -> bool                                           # KST 오늘 첫 호출이면 True
def evaluate_badges(user, rules=None) -> list[Badge]                          # 새로 획득한 배지 반환 (+알림). rules로 평가할 규칙 제한
def on_thread_created(thread) / on_thread_deleted(thread)                    # *_deleted 훅은 .delete() **전에** 호출
def on_account_deleted(user)                                                  # 계정 삭제 전: 남이 이 계정 때문에 얻은 점수 회수
def on_comment_created(comment) / on_comment_deleted(comment)
def on_thread_liked(thread, liker) / on_thread_unliked(thread, liker)
def on_follow(follower, following)                                            # FOLLOWER_10 배지 평가
def on_shelf_changed(user)                                                    # READ_10, REVIEWER_5 평가

# notifications/services.py
def notify(recipient, type: str, *, actor=None, thread=None, comment=None, payload=None) -> Notification | None
                                                                              # recipient == actor 이면 None
def delete_for_threads(thread_ids) / delete_for_comments(comment_ids)         # 삭제 전: 그 콘텐츠의 좋아요·댓글 알림 삭제
def delete_for_account(user)                                                  # 계정 삭제 전: 그 계정의 글·댓글·좋아요가 만든 알림 삭제
```
- 랭크가 오르면 `LEVEL_UP` 알림을, 배지를 얻으면 `BADGE_ACQUIRED` 알림을 만든다.
- `record_attendance`는 로그인, 구글 로그인, 회원가입, `GET /users/me/` 시점에 호출한다.
- 훅은 **점수·배지만** 다룬다. `FOLLOW`/`THREAD_LIKE`/`THREAD_COMMENT` 알림은 뷰가 `notify()`로 직접 만든다. `notify`는 읽지 않은 같은 `FOLLOW`/`THREAD_LIKE` 알림이 있으면 새로 만들지 않고 그것을 돌려준다(좋아요 토글 스팸 방지).
- `on_thread_deleted`는 스레드 점수와 함께 그 스레드가 받은 `LIKE_RECEIVED`, 그 스레드에 달린 댓글들의 `COMMENT` 점수까지 회수한다(CASCADE로 사라지므로). `LIKE_RECEIVED`는 `ThreadLike` 행이 아니라 원장 키 범위 `[thread_id*10**10, (thread_id+1)*10**10)`로 찾으므로, 좋아요 행이 먼저 사라진 경우(좋아요한 계정 삭제 등)도 회수된다. 저장되지 않은 인스턴스로 부르면 `ValueError`.
- 회수는 **실제로 지운 원장 행만큼만** 점수를 뺀다. 행을 잠그고 읽은 뒤 `(user, points)` 묶음별로 pk 삭제하고 삭제 건수 × points를 뺀다. 같은 대상을 두 번(또는 동시에) 회수해도 두 번 빠지지 않는다. `threads.services.delete_thread`/`delete_comment`는 대상 행을 먼저 `select_for_update`로 잠그고, 이미 없으면 아무것도 하지 않는다(False 반환).
- `on_account_deleted(user)`: 그 사용자의 스레드마다 `on_thread_deleted`(행 잠금, 댓글 단 사람들의 `COMMENT` 점수 회수)를 부르고, 그 사용자가 누른 좋아요로 다른 작성자가 받은 `LIKE_RECEIVED`를 회수한다. 본인의 원장·출석·댓글 점수는 계정과 함께 CASCADE로 지워진다(댓글 점수는 작성자 본인 것뿐이다). `accounts.services.delete_account`가 한 트랜잭션에서 `on_account_deleted` → `delete_for_account` → refresh 토큰 전체 블랙리스트 → `user.delete()` 순으로 실행한다.
- `LIKE_RECEIVED`의 `object_id`는 `like_object_id(thread_id, liker_id) = thread_id * 10**10 + liker_id`이다(같은 사람의 재좋아요로 중복 지급 불가). 헬퍼: `rank_for(reputation) -> "R1".."R5"`.
- 알림 문장은 `notifications.messages.render_message(notification) -> str`로 만든다(wave 2 Notification 직렬화의 `message`).

## 4. API 명세 (prefix `/api/v1`)

표기: 🔓 공개, 🔐 로그인 필요, 👑 staff 전용, 📄 페이지네이션 적용

### 4.1 직렬화 형태 (Shape)
```
UserMini      {id, username, rank}
UserPublic    {id, username, bio, rank, reputation, date_joined, followers_count, followings_count,
               threads_count, read_count, is_following, badges: [BadgeOut]}
                                    # badges = 모든 배지(threshold, code 순). 아직 못 얻은 배지는 acquired_at null
Me            {id, username, email, bio, rank, reputation, attendance_count, date_joined, is_staff,
               followers_count, followings_count, favorite_categories: [CategoryOut],
               unread_notifications, has_google: bool, has_password: bool}
CategoryOut   {id, name, slug, book_count}
BookMini      {id, title, author, cover}
BookList      {id, title, author, publisher, cover, pubdate, category: {id, name},
               customer_review_rank, rating_avg, rating_count}
BookDetail    BookList + {subtitle, description, isbn13, threads_count, shelf_count,
               rating_distribution: {"1": n, ..., "5": n}, my_shelf: ShelfOut|null}
ShelfOut      {id, status, rating, started_at, finished_at, updated_at}
ShelfEntry    ShelfOut + {book: BookList}
ThreadList    {id, title, excerpt(200자), book: BookMini, user: UserMini, read_date,
               like_count, comment_count, is_liked, created_at, updated_at}
ThreadDetail  ThreadList - excerpt + {content, is_owner, my_rating}   # my_rating = 작성자의 해당 도서 별점
CommentOut    {id, thread, user: UserMini, content, is_owner, created_at, updated_at}
BadgeOut      {code, name, description, icon, acquired_at|null}
Notification  {id, type, actor: UserMini|null, thread: {id, title}|null, comment_id, payload,
               message(서버가 만든 한국어 문장), is_read, created_at}
RecItem       {book: BookList, reason}
```

### 4.2 인증 `/auth/`
| Method | Path | 권한 | 요청 | 응답 |
|---|---|---|---|---|
| POST | /auth/register/ | 🔓 throttle register | {username, email, password1, password2} | 201 `{access, user: Me}` + refresh 쿠키 |
| POST | /auth/login/ | 🔓 throttle login + login_failure | {username, password} | 200 `{access, user: Me}` + refresh 쿠키 / 401 `invalid_credentials` / 429 `throttled` |
| POST | /auth/token/refresh/ | 🔓 (쿠키) | – | 200 `{access}` + 회전된 refresh 쿠키 / 401 `token_not_valid` (쿠키 삭제 조건은 아래) |
| POST | /auth/logout/ | 🔓 (쿠키) | – | 204, refresh 블랙리스트 등록 + 쿠키 삭제 |
| POST | /auth/google/ | 🔓 throttle login | {credential} | 200 `{access, user: Me, created}` / 400 `invalid_google_token` / 409 `email_conflict` |
| POST | /auth/password/change/ | 🔐 | {old_password, new_password1, new_password2} | 204 (Django 비밀번호 검증기 적용) |
| GET | /auth/config/ | 🔓 (스로틀 없음) | – | 200 `{"google_client_id": string \| null}`. 서버에 `GOOGLE_CLIENT_ID`가 없거나 비어 있으면 null. `Cache-Control: public, max-age=300` |

- 회원가입 검증: username 3~20자(영문·숫자·`_`), email 필수이며 대소문자 무시 unique, 비밀번호는 Django validators를 적용한다.
- username은 대소문자 무시 unique이며, 로그인도 대소문자를 무시한다. 예약어(`me`, `ranking`, `admin`, `administrator`, `root`, `staff`, `system`, `moderator`, `support`)는 쓸 수 없다(`/users/{username}/` 라우트 충돌 방지).
- 인증 뷰(`/auth/*`)는 `authentication_classes = []`이다. 만료된 Bearer 헤더가 있어도 로그인·갱신이 막히지 않는다.
- 로그인 스로틀: IP별 `login`(10/min)에 더해, **아이디별 로그인 실패** `login_failure`(10/hour)가 있다. 키는 앞뒤 공백을 지우고 소문자로 바꾼 username(해시)이다. 요청 검증이 끝난 뒤 시도 1회를 원자적으로 예약하고(병렬 추측으로 한도를 넘을 수 없다), 로그인에 성공하면 예약을 돌려준다. 그래서 성공한 로그인과 400 검증 오류는 세지 않고 `invalid_credentials`만 센다. 한도를 넘으면 맞는 비밀번호여도 429다(창은 첫 실패부터 1시간 고정). 여러 IP에서 한 계정을 노리는 비밀번호 대입을 막는 대신, 공격자가 특정 계정의 로그인을 최대 1시간 막을 수 있다(수용한 트레이드오프).
- refresh 회전과 동시 요청: 회전은 이전 토큰의 `BlacklistedToken` 행(unique)을 넣는 것으로 "선점"하므로 같은 토큰으로 동시에 와도 새 토큰은 하나만 만들어진다. 회전 결과는 이전 토큰의 `jti`를 키로 **30초** 캐시에 남는다(`accounts.tokens.REFRESH_GRACE_SECONDS`). 이 창 안에 같은 이전 토큰으로 다시 오면(여러 탭, 재시도) 401 대신 **같은 새 쌍**(200, 같은 쿠키)을 준다. 단, 그 새 refresh가 로그아웃·비밀번호 변경으로 이미 폐기됐다면 주지 않는다(그사이 다시 회전됐으면 최대 3단계까지 최신 쌍을 따라간다).
- refresh 401의 쿠키 처리: 쿠키가 없음·형식 오류·만료·서명 불일치, 사용자가 비활성·삭제됨이면 **쿠키를 삭제**한다. 창이 지난 뒤 이미 회전·로그아웃된(블랙리스트) 토큰이면 401이지만 **쿠키는 지우지 않는다**(동시 요청이 방금 브라우저에 새 쿠키를 심었을 수 있으므로).
- 로그아웃은 받은 토큰과 함께, 유예 창 안에서 그 토큰이 회전돼 생긴 후속 토큰도 블랙리스트에 넣는다.
- `/auth/config/`: 프론트는 빌드 환경변수 대신 이 값으로 구글 버튼 표시 여부와 client ID를 정한다(프론트·백엔드 설정 불일치로 버튼은 보이는데 503이 나던 문제). client ID는 공개 값이다. 상수 응답이라 스로틀을 걸지 않아 anon 예산을 쓰지 않는다.
- 수용한 위험(문서화): ① access 토큰은 상태가 없으므로 로그아웃·비밀번호 변경 뒤에도 만료(최대 15분)까지 유효하다. refresh는 즉시 폐기된다. ② 비밀번호가 없는 구글 전용 계정은 access 토큰만으로(기존 비밀번호 확인 없이) 첫 비밀번호를 정할 수 있다. access 토큰은 메모리에만 있고 15분짜리라 수용한다.
- 회원가입도 로그인처럼 출석을 기록한다.
- 구글 오류 코드: 서버에 `GOOGLE_CLIENT_ID`가 없으면 503 `google_login_disabled`, 구글 공개키 조회 실패는 503 `google_unavailable`, 비활성 계정은 403 `account_inactive`.
- 구글 공개키: 모듈 단위 전송 객체(`accounts.google.CachingCertsRequest`, 공유 `requests.Session`, 타임아웃 5초)로 가져오고, 구글의 `Cache-Control: max-age`만큼(최대 6시간, 없으면 1시간) 프로세스 메모리에 둔다. 실패한 응답은 캐시하지 않는다. 서명된 JWT 형태가 아닌 credential(점 3개, RS256, `kid` 헤더)은 네트워크 없이 400이다. 모르는 `kid`는 최대 1분에 한 번만 다시 가져온다.
- 비밀번호 변경은 그 사용자의 **모든 refresh 토큰을 블랙리스트에 넣고** 현재 세션에는 새 refresh 쿠키를 준다(204). 비밀번호가 없는 구글 전용 계정은 `old_password` 없이 처음 비밀번호를 정할 수 있다.
- 구글: `sub`가 일치하면 그 계정으로 로그인한다. 같은 email의 **로컬 계정이 이미 있고 연결돼 있지 않으면 자동으로 연결하지 않고 409**를 준다. 없으면 새로 만든다. username은 email 앞부분을 정규화하고 중복이면 숫자를 붙인다. 비밀번호는 `set_unusable_password()`로 둔다.

### 4.3 사용자 `/users/`
| Method | Path | 권한 | 비고 |
|---|---|---|---|
| GET | /users/me/ | 🔐 | `Me`. 출석을 기록한다. |
| PATCH | /users/me/ | 🔐 | {email?, bio?, favorite_category_ids?} → `Me` (username 변경 불가) |
| DELETE | /users/me/ | 🔐 | {password} (구글 전용 계정은 {confirm: "탈퇴"}) → 204 |
| GET | /users/ranking/ | 🔓 📄 | reputation 내림차순(동점은 가입이 빠른 순) `UserMini + reputation + is_following`. 비활성 계정과 운영자(`is_staff` 또는 `is_superuser`)는 빠진다 |
| GET | /users/{username}/ | 🔓 | `UserPublic`. 없거나 비활성 계정이면 404 |
| POST / DELETE | /users/{username}/follow/ | 🔐 | `{following: bool, followers_count}` (200, 멱등). 자기 자신이면 400 `cannot_follow_self`. 새 팔로우만 FOLLOW 알림 |
| GET | /users/{username}/followers/ , /followings/ | 🔓 📄 | `UserMini + is_following`(보는 사람 기준), 최근 팔로우 순 |
| GET | /users/{username}/threads/ | 🔓 📄 | `ThreadList` |
| GET | /users/{username}/shelf/?status= | 🔓 📄 | `ShelfEntry` |
| GET | /users/{username}/stats/?year=YYYY | 🔓 | `{year, activity: {"YYYY-MM-DD": n}, read_by_month: {"1".."12": n}, genre_distribution: [{category: {id, name}, count}], shelf_counts: {WISH, READING, READ}}` |

- `{username}`은 정확히 일치하는 계정을 먼저 찾고, 없으면 대소문자를 무시해 찾는다(`accounts.selectors.get_active_user_or_404`). 비활성 계정은 프로필·목록·팔로워 수에서 모두 빠진다.
- stats: `year` 기본값은 올해(KST), 1900~올해 밖이면 400. `activity`는 그 해 KST 날짜별 (숨김 아닌 스레드 + 숨김 아닌 스레드에 단 숨김 아닌 댓글) 수이며 활동이 있는 날만 담는다. `read_by_month`는 그 해 `finished_at` 기준 READ 권수(12개월 키 모두 포함). `genre_distribution`(READ, 많은 순)과 `shelf_counts`는 전체 기간이다.

### 4.4 도서 `/books/`
| Method | Path | 권한 | 비고 |
|---|---|---|---|
| GET | /books/?search=&category=&ordering= | 🔓 📄 | `BookList`. search는 title, author, publisher를 icontains로 찾는다. category는 id. ordering ∈ `-popularity`(기본), `-rating`, `-pubdate`, `title`, `-customer_review_rank` |
| GET | /books/autocomplete/?q= | 🔓 | 최대 8개 `BookMini`. q가 2자 미만이면 [] |
| GET | /books/categories/ | 🔓 | `[CategoryOut]` (페이지네이션 없음) |
| GET | /books/top/ | 🔓 | 인기 10권 `[BookList]` |
| GET | /books/featured/ | 🔓 | `is_featured` 3권 `[BookList]`. 없으면 인기 상위 3권 |
| GET | /books/{id}/ | 🔓 | `BookDetail` (my_shelf는 로그인했을 때만) |
| GET | /books/{id}/similar/ | 🔓 | 최대 8개 `[BookList]` (§4.8 참고) |
| PUT | /books/{id}/shelf/ | 🔐 | {status, rating?, started_at?, finished_at?} → `ShelfOut` (upsert). status가 READ이고 finished_at이 없으면 오늘 날짜를 넣는다 |
| DELETE | /books/{id}/shelf/ | 🔐 | 204 |
| GET | /shelf/?status= | 🔐 📄 | 내 서재 `ShelfEntry` |

### 4.5 스레드·댓글
| Method | Path | 권한 | 비고 |
|---|---|---|---|
| GET | /threads/?book=&user=&feed=following&search=&ordering= | 🔓 📄 | `ThreadList`. `feed=following`은 🔐. ordering ∈ `-created_at`(기본), `-like_count` |
| POST | /threads/ | 🔐 | {book, title, content, read_date?} → 201 `ThreadDetail` |
| GET | /threads/top/ | 🔓 | 최근 30일 좋아요 상위 5개 `[ThreadList]` |
| GET | /threads/{id}/ | 🔓 | `ThreadDetail` |
| PATCH | /threads/{id}/ | 🔐 작성자 | {title?, content?, read_date?} (book 변경 불가) |
| DELETE | /threads/{id}/ | 🔐 작성자·staff | 204 |
| POST / DELETE | /threads/{id}/like/ | 🔐 | `{liked, like_count}` (멱등) |
| GET | /threads/{id}/comments/ | 🔓 📄 | `CommentOut` (오래된 순) |
| POST | /threads/{id}/comments/ | 🔐 | {content} → 201 `CommentOut` |
| PATCH | /comments/{id}/ | 🔐 작성자 | {content} |
| DELETE | /comments/{id}/ | 🔐 작성자·스레드 작성자·staff | 204 |

숨김 처리(`is_hidden`)된 스레드·댓글은 목록에서 빠지고, 상세 조회하면 404다(staff는 예외).

wave 2 구현 노트(threads):
- staff 응답에만 ThreadList·ThreadDetail·CommentOut에 `is_hidden`이 추가된다. `comment_count`는 숨김 댓글을 뺀 수다.
- `/threads/top/`은 최근 30일에 작성된 글을 좋아요 수, 최신순으로 고르고, 5개가 안 되면 전체 기간 인기글로 채운다.
- PATCH 본문에 `book`이 있으면 400(`details.book`). PUT은 405. `read_date`는 미래 불가, `null`로 지울 수 있다.
- 좋아요 취소(DELETE /like/)도 `200 {liked: false, like_count}`를 준다. 목록의 빈 쿼리 값(`?search=`)은 무시하고, 잘못된 `ordering`/`feed`는 400.
- `/users/{username}/threads/`는 프로필과 같은 조회(`get_active_user_or_404`: 활성 사용자, 정확히 일치 후 대소문자 무시)로 404를 판단한다. `GET /threads/?user=`는 대소문자 무시 일치다.
- `/comments/{id}/`는 PATCH·DELETE만 받는다(GET 405).

### 4.6 알림 `/notifications/`
| Method | Path | 권한 | 비고 |
|---|---|---|---|
| GET | /notifications/?unread=true | 🔐 📄 | `Notification` |
| GET | /notifications/unread-count/ | 🔐 | `{count}` |
| POST | /notifications/{id}/read/ | 🔐 본인 | 204 (남의 알림이면 404) |
| POST | /notifications/read-all/ | 🔐 | 204 |

- 좋아요·댓글 알림은 그 콘텐츠와 함께 지워진다. 댓글을 지우면(API·관리자·스레드 삭제 CASCADE·계정 삭제) 그 댓글의 `THREAD_COMMENT` 알림을, 스레드를 지우면 그 스레드의 `THREAD_LIKE`·`THREAD_COMMENT` 알림을 지운다. 계정을 지우면 그 계정의 글·댓글에 대한 알림과 그 계정이 누른 좋아요의 `THREAD_LIKE` 알림을 지운다. `FOLLOW`, `LEVEL_UP`, `BADGE_ACQUIRED`, `CONTENT_HIDDEN`은 그대로 둔다(FK는 SET_NULL).

### 4.7 모더레이션
| Method | Path | 권한 | 비고 |
|---|---|---|---|
| POST | /reports/ | 🔐 | {target_type: "thread"\|"comment", target_id, reason, detail?(≤500)} → 201 `{id, target_type, target_id, reason, detail, created_at}`. 중복이면 409 `conflict`. 자기 글은 400 `own_content`. 대상이 없거나 숨김이면 404. 검증 오류는 `details`의 `target_type`/`target_id`/`reason`/`detail` 키 |
| GET | /moderation/reports/?status= | 👑 📄 | status 기본 PENDING. `ReportOut {id, target_type, target: {id, excerpt, title, content, user: UserMini, is_hidden, thread_id}, reason, detail, reporter: UserMini, status, created_at, resolved_by: UserMini\|null, resolved_at, report_count}` — `excerpt`는 스레드 제목 또는 댓글 앞 100자, `title`은 스레드 제목(댓글이면 null), `content`는 본문 앞 100자, `thread_id`는 스레드 자신 또는 댓글의 부모 스레드 id, `report_count`는 같은 대상의 PENDING 신고 수 |
| POST | /moderation/reports/{id}/resolve/ | 👑 | {action: "hide"\|"dismiss"} → 200 `ReportOut`. hide면 대상을 숨기고 같은 대상의 PENDING 신고를 모두 RESOLVED로 바꾸며 작성자에게 CONTENT_HIDDEN 알림을 보낸다. dismiss는 그 신고만 DISMISSED. 이미 처리된 신고면 409 |
| POST | /moderation/{thread\|comment}/{id}/unhide/ | 👑 | 숨김 해제 → 200 `{target_type, id, is_hidden: false}` (멱등) |

### 4.8 추천 `/recommendations/`
| Method | Path | 권한 | 비고 |
|---|---|---|---|
| GET | /recommendations/options/ | 🔓 | `{categories: [CategoryOut], moods: [{value, label}], difficulties: [{value, label}]}`. value는 고정 영문 코드, label은 한국어 |
| POST | /recommendations/ | 🔐 throttle ai | {category: id\|null, mood, difficulty, extra_request?(≤300자)} → 200 `{id, source: "AI"\|"FALLBACK", fallback_reason, items: [RecItem](3개)}`. category를 생략하거나 null이면 전체 분야 |
| GET | /recommendations/history/ | 🔐 📄 | `{id, params: {category, category_name, mood, difficulty, extra_request}, source, fallback_reason, items: [RecItem + feedback: 1\|-1\|null], created_at}` |
| POST | /recommendations/{id}/feedback/ | 🔐 본인 로그 | {book_id, value: 1\|-1} → 204. (log, book, user) 기준 **upsert**라 👍→👎 전환도 204. 남의 로그·없는 로그 404, 로그에 없는 책 400 |
| GET | /recommendations/for-you/ | 🔐 | 최대 12개 `[RecItem]` **일반 배열(페이지네이션 없음)** (LLM 미사용. reason은 템플릿 문장) |
| GET | /recommendations/health/ | 👑 | `{vector_count, book_count, embedding_model, api_configured}` + `{collection, configured_embedding_model, chat_model, model_mismatch}` |

옵션 코드(값은 바뀌지 않는다):
- mood: calm 잔잔한, warm 따뜻한, healing 힐링되는, cheerful 유쾌한, melancholy 우울한, realistic 현실적인, solitary 고독한, tragic 비극적인, intense 강렬한, suspense 긴장감 있는, immersive 몰입되는, dark 어두운, dreamy 몽환적인, philosophical 철학적인, reflective 사색적인, romantic 로맨틱한
- difficulty: light 가볍게 읽기, easy 편하게 읽기, normal 일반 독서, focused 집중 독서, challenging 도전 독서

추천 파이프라인:
1. 입력을 검증한다. mood와 difficulty는 choices이고 extra_request는 300자 이하다.
2. 검색 질의는 템플릿으로 만든다. 확장 LLM 호출은 `extra_request`가 있을 때만 하며 결과를 캐시한다.
3. 벡터 검색 결과에 같은 카테고리 우선 가중치를 준다. category filter로 결과가 k개보다 적으면 범위를 넓힌다.
4. 후보를 정리한다. 이미 서재에 있는 책을 제외하고, 제목 정규화로 판본 중복을 없애고, 20개로 자른다.
5. LLM이 3개를 고른다. 구조화 출력(pydantic)으로 받고, 후보 id만 허용한다.
6. 다음 경우에는 **폴백**한다: 키 없음, 벡터 DB가 비어 있음, 타임아웃, 파싱 실패, 결과가 3개 미만. 폴백은 같은 카테고리에서 popularity와 customer_review_rank 순으로 채우며, `source`는 결과에 하나라도 폴백이 섞이면 `FALLBACK`이다.

`fallback_reason` (POST 응답과 history 항목):
- `null`: `source`가 `AI`.
- `"not_configured"`: API 키 없음, 컬렉션 없음·비어 있음, 임베딩 모델 불일치, 제공자 인증 오류(401/403). 다시 시도해도 소용없다.
- `"unavailable"`: 타임아웃, API 오류, 응답 파싱 실패·거절, AI가 고른 책이 하나도 후보에 없음, 예상 못 한 예외. 다시 시도하면 될 수 있다.
- `"no_candidates"`: 제외(서재·스레드·👎·판본) 후 후보가 남지 않음.
- `"partial"`: AI가 유효한 책을 1~2권만 골라 나머지를 폴백으로 채움(`source`는 지금처럼 `FALLBACK`).
- 값은 마이그레이션 없이 `RecommendationLog.params["_fallback_reason"]`에 저장하고, history의 `params`에서는 이 키를 빼고 최상위 `fallback_reason`으로 준다. 이 값이 없던 예전 로그는 null이다.

그 밖의 규칙:
- similar와 for-you는 벡터 DB가 있으면 저장된 임베딩을 쓰고(LLM 미사용), 없으면 같은 카테고리 인기순으로 대체한다.
- for-you의 사용자 취향 벡터는 READ·별점 4점 이상 책(가중치 2), READING·WISH 책(가중치 1), 작성한 스레드의 책 임베딩을 가중 평균해서 만든다. 데이터가 없으면 favorite_categories 인기순을 쓴다.
- OpenAI와 Chroma 클라이언트는 프로세스 싱글턴으로 둔다. 테스트에서는 `recommendations.clients`를 가짜(fake)로 교체한다.

wave 2 구현 노트(recommendations):
- 후보 정리는 서재 책뿐 아니라 **내가 스레드를 쓴 책, 👎 피드백한 책, 그 책들의 다른 판본**도 뺀다. 임베딩 모델이 컬렉션 메타데이터와 다를 때도 폴백한다(LLM·임베딩 호출 없음). 폴백이 카테고리에서 3권을 못 채우면 전체 인기순으로 넓힌다.
- for-you 가중치: READ 또는 별점 4점 이상 2, READING·WISH·내 스레드·👍 피드백 1, 별점 1~2점은 취향 신호에서 제외. 결과마다 가장 가까운 씨앗 책 제목으로 이유를 만든다. 벡터가 없으면 내가 자주 담은 카테고리 → favorite_categories → 전체 인기순으로 채운다. 캐시 10분(키 `rec:for-you:v2:…`), 키에 서재·스레드·피드백·관심 장르 서명이 들어가서 바뀌면 바로 갱신된다.
- for-you 인기 도서의 reason은 카테고리를 어디서 얻었는지 말한다: 관심 장르(favorite_categories)에 든 카테고리면 "관심 분야로 고르신 {카테고리} 인기 도서", 서재(READ·별점·READING·WISH)에서 나온 카테고리면 "자주 담으신 {카테고리} 분야의 인기 도서예요.", 스레드·👍 피드백에서만 나온 카테고리면 "관심을 보이신 {카테고리} 분야의 인기 도서예요.", 전체 인기순(씨앗·관심 장르가 없는 첫 사용자, 그리고 남은 자리 채우기)은 "지금 많이 읽히는 책". 관심 장르이면서 서재에도 있는 카테고리는 관심 장르 문구를 쓴다.
- similar는 API 키 없이 저장된 임베딩만 쓴다. 응답에 `Cache-Control: public, max-age=300`, 서버 캐시 1시간(폴백 결과는 10분).
- 사용자 입력과 도서 텍스트는 프롬프트의 `<request>`·`<reader>`·`<candidates>` 블록 안에 JSON으로만 들어가고 `<`·`>`는 이스케이프한다. 확장 질의는 짧은 타임아웃(최대 10초)과 재시도 0회로 호출하고, 실패해도 템플릿 질의로 계속한다.

## 5. 데이터 커맨드
- `manage.py import_books fixtures/master_data.json [--featured 99,3892,777]`가 원본 JSON(books.category, books.book)을 읽어 하는 일:
  - HTML 엔티티를 풀고 공백을 정리한다.
  - **카테고리를 재분류**한다.
    - 만화 출판사와 시리즈 패턴(대원씨아이(만화), 학산문화사(만화), 서울미디어코믹스, 디앤씨웹툰비즈, 영상출판미디어 등, 제목의 `S/L/J코믹스`·`SL Comic`·`- 만화`)이면 만화/웹툰으로 보낸다. 단 `(단행본)`·`(라이트노벨)` 임프린트와 `Novel`/`L Books`/`소설`/`에세이`/`대본집`이 붙은 책은 제외한다. **`\d+권$` 단독은 쓰지 않는다**(소설·수험서 세트 `전4권`이 대거 만화로 오분류됨). 우선순위: 만화 > 수험서 > 알라딘 분류 경로 > 기존 카테고리 > 기타.
    - 시험·기출·자격증·공무원·토익 키워드면 수험서/자격증으로 보낸다. '시' 부분 문자열 매칭 버그를 고친다.
  - 굿즈(퍼즐·굿즈·한정판 굿즈)는 건너뛴다.
  - 표지는 고해상도 URL로 바꾼다.
  - isbn13 기준으로 upsert한다.
  - 원본 pk를 `--featured` 매핑에 쓴다.
- `manage.py seed_demo`: 데모 사용자 5명(비밀번호 `demo1234!`), 스레드, 댓글, 서재, 팔로우, 신고 1건, staff 계정 `admin/admin1234!`를 만든다. dev 전용이다.
- `manage.py fetch_aladin [--query-type Bestseller|BlogBest|ItemNewSpecial ...] [--months YYYY-MM:YYYY-MM] [--pages N] [--output fixtures/aladin_raw.json]`: `settings.ALADIN_TTB_KEY`로 알라딘 API를 호출해 import_books 입력 형식(알라딘 분류 경로 `aladin_category` 포함)으로 저장한다. 키는 출력·에러 메시지에서 가린다.
- 카테고리 slug: novel, poem-essay, economy-business, self-help, humanities, science-it, kids-teens, comics, exam, etc (order 1~10).
- `manage.py embed_books [--rebuild] [--batch-size 100] [--dry-run]`: 컬렉션 메타데이터에 모델명·차원을 저장하고(다른 모델이면 `--rebuild` 없이는 거부), 내용 해시로 증분 갱신하며, 삭제된 책을 정리한다. 실패한 배치는 요약하고 다음 실행 때 이어서 한다(인증 오류나 3회 연속 실패면 중단). 키는 출력하지 않는다. Chroma 로컬 모드는 단일 프로세스용이므로 API 서버를 끈 상태에서 돌리거나 끝난 뒤 재시작한다.
- `manage.py vector_health [--strict]`: 벡터 수, 모델 일치 여부, 벡터 없는 책·내용이 바뀐 책·고아 벡터를 보여 준다(API 호출 없음).

## 6. 프론트엔드 구조

```
src/
  main.js  App.vue
  api/            http.js(axios 인스턴스·인터셉터) + auth.js users.js books.js shelf.js threads.js comments.js
                  notifications.js moderation.js recommendations.js
  stores/         auth.js(accessToken 메모리, me, bootstrap/login/logout/refresh) notifications.js(unread count, 폴링 60s)
                  books.js(categories 캐시) ui.js(toast 큐, confirm)
  composables/    useAsync usePaginatedList useInfiniteScroll useToast useConfirm useClickOutside
                  useGoogleSignIn useRequireAuth useUnsavedChangesGuard useDocumentTitle
  router/         index.js (lazy import, meta: requiresAuth / guestOnly / staffOnly / title)
  components/
    common/       BaseButton BaseModal ConfirmDialog ToastHost Spinner Skeleton EmptyState FormField
                  Chip TabNav PageHeader Pagination StarRating UserAvatar BookCover AppIcon
    layout/       AppHeader AppFooter PageShell AppLogo HeaderSearch NotificationBell UserMenu MobileNav
                  navLinks.js
    book/ thread/ comment/ profile/ ai/ auth/ moderation/ notification/ shelf/
  views/          home/ books/ threads/ profile/ auth/ settings/ ai/ notifications/ admin/ errors/
  assets/styles/  tokens.css base.css utilities.css
  assets/images/badges/  (기존 배지 PNG)
  utils/          format.js(date, relative, truncate, number, rating) constants.js(SHELF_STATUS, RANKS,
                  REPORT_REASONS, NOTIFICATION_TYPES, BOOK_ORDERING, MOODS/DIFFICULTIES 폴백, LIMITS)
                  redirect.js(safeRedirect) dom.js(포커스·스크롤 잠금·레이어 스택)
  test/           mockAdapter.js (axios 어댑터 목)
```

### 6.1 인증 흐름
1. 앱이 시작되면 `auth.bootstrap()`이 `POST /auth/token/refresh/`를 호출한다(쿠키). 성공하면 access를 메모리에 저장하고 `GET /users/me/`를 호출한다. 실패하면 비로그인 상태로 둔다. 라우터 가드는 bootstrap이 끝날 때까지 기다린다.
2. axios 요청 인터셉터가 `Authorization: Bearer <access>`를 붙인다.
3. 응답이 401이면 refresh를 **단일 비행(single-flight)** 으로 1회 시도하고 원 요청을 재시도한다. refresh가 실패하면 상태를 비우고, requiresAuth 페이지라면 `/signin?redirect=...`로 보낸다.
4. Pinia persist는 쓰지 않는다. 토큰과 개인정보를 localStorage에 저장하지 않는다.
5. 구글 로그인은 `google.accounts.id.initialize({client_id, callback})`와 `renderButton`을 쓰고, 스크립트는 동적으로 로드한다(`useGoogleSignIn`). credential을 `/auth/google/`로 보낸다.

### 6.2 라우트
| Path | View | meta |
|---|---|---|
| / | home/HomeView | |
| /books | books/BookBrowseView (?q, category, ordering. 카테고리·검색·베스트셀러를 하나로 통합, 무한 스크롤) | |
| /books/:id | books/BookDetailView (서재·별점, 비슷한 책, 스레드 목록) | |
| /books/:id/threads/new | threads/ThreadFormView | requiresAuth |
| /threads | threads/ThreadFeedView (탭: 최신 / 인기 / 팔로잉) | |
| /threads/:id | threads/ThreadDetailView (좋아요, 수정, 삭제, 신고, 댓글 CRUD) | |
| /threads/:id/edit | threads/ThreadFormView | requiresAuth |
| /users/:username | profile/ProfileView (탭: 기록 / 서재 / 배지 / 통계, 팔로워 모달) | |
| /ranking | profile/RankingView | |
| /ai | ai/AiView (추천 + 기록 탭 + 피드백, For You 섹션) | requiresAuth |
| /notifications | notifications/NotificationsView | requiresAuth |
| /settings | settings/SettingsView (프로필·관심 장르, 비밀번호, 탈퇴) | requiresAuth |
| /signin, /signup | auth/SignInView, auth/SignUpView | guestOnly |
| /admin/reports | admin/ReportsView | requiresAuth, staffOnly |
| /:pathMatch(.*)* | errors/NotFoundView | |

### 6.3 개발 서버
- `vite.config.js`의 server.proxy는 `/api`를 `http://127.0.0.1:8000`으로 보낸다. `VITE_API_BASE_URL`이 비어 있으면 같은 오리진으로 요청한다.
- 구글 버튼은 `GET /api/v1/auth/config/`의 `google_client_id`로 정한다(null이면 숨긴다). 서버 설정과 어긋날 수 있는 `VITE_GOOGLE_CLIENT_ID`에 의존하지 않는다(§4.2).

### 6.4 디자인 토큰 (assets/styles/tokens.css)
```
--garden-50 #f0f5f1  --garden-100 #dce8df --garden-200 #b8d1be --garden-300 #8fb89a --garden-400 #6a9d78
--garden-500 #4a7c5a --garden-600 #3d6a4b --garden-700 #2f4f3a --garden-800 #243d2d --garden-900 #1a2c21
--warm-50 #fdfcf8 --warm-100 #f9f6ef --warm-200 #f3ede0 --warm-300 #e8dcc6 --warm-400 #d4c4a8 --warm-500 #bfa882
--text-strong var(--garden-900) --text var(--garden-700) --text-muted var(--garden-600) --text-inverse #fff
--surface #fff --surface-muted var(--warm-50) --border var(--warm-300)
--danger #dc2626 --danger-soft #fef2f2 --gold #f59e0b --gold-soft #fef3c7 --info #2563eb
--font-sans 'Pretendard Variable', Pretendard, -apple-system, 'Noto Sans KR', sans-serif
--font-serif 'Noto Serif KR', serif
--fs-12 .75rem --fs-14 .875rem --fs-16 1rem --fs-18 1.125rem --fs-20 1.25rem --fs-24 1.5rem --fs-32 2rem --fs-40 2.5rem
--sp-1 4px --sp-2 8px --sp-3 12px --sp-4 16px --sp-5 20px --sp-6 24px --sp-8 32px --sp-10 40px --sp-12 48px --sp-16 64px
--radius-sm 8px --radius-md 12px --radius-lg 16px --radius-xl 24px --radius-pill 999px
--shadow-xs 0 2px 8px rgba(47,79,58,.06) --shadow-sm 0 4px 12px rgba(47,79,58,.08)
--shadow-md 0 8px 24px rgba(47,79,58,.10) --shadow-lg 0 20px 48px rgba(47,79,58,.14)
--focus-ring 0 0 0 3px rgba(74,124,90,.45)
--header-h 72px --container 1200px --ease cubic-bezier(.25,.46,.45,.94) --dur-fast .2s --dur .3s
--z-header 100 --z-dropdown 200 --z-modal 1000 --z-toast 1100
```
- 브레이크포인트는 480, 768, 1024, 1200이다. 텍스트에 `--garden-400` 이하의 연한 색을 쓰지 않는다(WCAG AA).
- `:focus-visible`에는 `box-shadow: var(--focus-ring)`을 적용한다. `prefers-reduced-motion`이면 애니메이션을 끈다. `<html lang="ko">`
- `alert`과 `confirm`은 쓰지 않는다. useToast와 useConfirm을 쓴다.
- **확장 토큰**(위 목록에 더해 tokens.css 하단에 둔다. 모두 흰 배경 대비를 확인한 값이다):
  `--border-strong`(폼 컨트롤 테두리, 3:1 이상 = garden-400), `--success`, `--success-soft`, `--info-soft`,
  `--warning-text`(#92400e), `--danger-strong`(#b91c1c), `--overlay`, `--header-bg`,
  랭크 색 `--rank-r1`(#8b5e34) `--rank-r2`(#4d7c0f) `--rank-r3`(garden-600) `--rank-r4`(#be185d) `--rank-r5`(#c2410c),
  아바타 배경 `--avatar-1..8`(흰 글자 4.5:1 이상)

### 6.5 프론트 공통 규약 (wave 1 기반 구현)
- **라우트 이름**: home, books, bookDetail, threadCreate, threads, threadDetail, threadEdit, profile, ranking, ai,
  notifications, settings, signin, signup, adminReports, notFound. 링크는 이름으로 만든다(`{ name: 'bookDetail', params: { id } }`).
  `:id`는 숫자만 매칭하고 props로 Number를 넘긴다(ThreadFormView는 `{bookId, threadId, mode}`, ProfileView는 `{username}`).
- 헤더 높이만큼의 오프셋은 App.vue의 `<main>`이 처리한다. `PageShell`은 컨테이너 폭과 위아래 여백만 담당한다.
- 경로가 바뀌면 `<main>`으로 포커스를 옮긴다(스크린리더 페이지 전환 안내). 같은 경로에서 쿼리만 바뀌면 스크롤을 유지한다.
- 에러는 모두 `ApiError {status, code, message, details}`로 정규화된다. 폼 필드 에러는 `getFieldErrors(err)`로 `{field: msg}`를 얻는다.
- 스토어는 alert·router를 쓰지 않는다. 화면이 `useToast()`/`useConfirm()`과 router를 쓴다.
- 로그인 필요 동작은 `useRequireAuth().requireAuth()`, 로그인 후 복귀는 `safeRedirect(route.query.redirect)`.
- 목록은 `usePaginatedList(fetcher, { params, mode })`. 무한 스크롤은 `useInfiniteScroll(sentinelRef, list.loadMore, { enabled })`.

## 7. 테스트·도구
- 백엔드: pytest, pytest-django, factory-boy. 테스트는 앱마다 `tests/` 디렉토리에 둔다. 버그 회귀 테스트는 필수다(비밀번호 평문 저장, 스레드 수정 500, 프로필 이메일 노출, 평판 무한 획득, 출석 UTC 기준, fixture 로드 시 시그널 작동).
- 린트: ruff(lint + format), 줄 길이 100
- 프론트: ESLint(flat, plugin-vue) + Prettier, Vitest + @vue/test-utils + jsdom. api/http, stores/auth, 주요 composable을 테스트한다.
- CI: `.github/workflows/ci.yml`에서 backend(ruff, pytest)와 frontend(lint, vitest, build)를 돌린다.

## 8. 백엔드 wave 1 구현 노트 (명세 대비 변경점)
- `config/wsgi.py`·`asgi.py`의 기본 설정은 `config.settings.prod`이다(배포 서버가 실수로 dev 설정을 쓰지 않도록). `manage.py`만 dev가 기본이다.
- 앱 URL 모듈은 `urlpatterns` 대신 prefix별 이름 있는 리스트를 내보내고 `config/urls.py`가 `/api/v1/<prefix>/`에 마운트한다: `accounts.urls.auth_urlpatterns`·`users_urlpatterns`, `books.urls.books_urlpatterns`·`shelf_urlpatterns`, `threads.urls.threads_urlpatterns`·`comments_urlpatterns`, `moderation.urls.reports_urlpatterns`·`moderation_urlpatterns`, `notifications.urls.notifications_urlpatterns`, `recommendations.urls.recommendations_urlpatterns`. wave 2는 이 리스트를 채운다.
- URL 이름: `auth-register`, `auth-login`, `auth-token-refresh`, `auth-logout`, `auth-google`, `auth-password-change`, `users-me`.
- 마이그레이션: `accounts`는 `0001_initial` + `0002_initial`(Category M2M 순환 의존으로 makemigrations가 자동 분할), `gamification/0002_seed_badges`가 기본 배지 7개를 만든다.
- `User.email`은 `blank=True`이고 대소문자 무시 unique 제약은 빈 문자열을 제외한다(`createsuperuser`·관리자 생성 호환). API 가입은 email을 필수로 받는다. `Book.publisher`, `Book.cover`도 `blank=True`(원본 데이터에 빈 값 존재, 500자 초과 표지 URL은 비운다).
- 공통 예외: 도메인 오류는 `core.exceptions.ApiError(code, message, status_code=400, details=None)`, 409는 `Conflict`. unique `IntegrityError`는 409 `conflict`로 바뀐다.
- 관리자(admin)도 서비스를 거친다: Thread·Comment·ThreadLike는 관리자에서 추가할 수 없고, 삭제(단건·"선택 삭제")는 `threads.services.delete_thread`/`delete_comment`/`unlike_thread`를 부른다. `user`·`book`·`thread`·`is_hidden`은 읽기 전용이다(숨김·해제는 모더레이션 API로만). User 삭제는 `accounts.services.delete_account`를 부른다. ReputationEvent는 추가·수정할 수 없고 삭제하면 `gamification.services.revoke`로 점수도 회수된다(사용자 삭제 시 CASCADE를 막지 않도록 삭제 권한은 유지). Book은 스레드가 있으면 PROTECT라 변경 없음.
- 테스트 픽스처(`Back/conftest.py`): `api_client`, `user`, `other_user`, `staff_user`, `auth_client`(Bearer), `staff_client`, 헬퍼 `make_auth_client(user)`. 팩토리는 `core/testing/factories.py`(모든 모델, 기본 비밀번호 `DEFAULT_PASSWORD = "testpass123!"`).

### 8.1 wave 2 도서·서재 (books)
- URL 이름: `books-list`, `books-autocomplete`, `books-categories`, `books-top`, `books-featured`, `books-detail`, `books-shelf`, `shelf-list`, `users-shelf`.
- `GET /books/`
  - `search`: 공백으로 나눈 단어(최대 5개)를 **모두** 포함하는 책을 찾는다. 각 단어는 title, author, publisher 중 하나에 icontains로 맞으면 된다. 앞뒤 공백만 있으면 검색하지 않고, 100자를 넘으면 400이다.
  - `category`: 숫자 id가 아니거나 없는 카테고리면 400 `validation_error`(`details.category`).
  - `ordering`: 모르는 값은 400, 빈 값은 기본값(`-popularity`)이다. 정렬 키는 아래와 같고 마지막은 항상 id다.
    - `-popularity`: popularity ↓, customer_review_rank ↓, pubdate ↓(null은 뒤), id ↓. `/books/top/`도 같은 순서다(커뮤니티 데이터가 없어도 의미 있는 순서).
    - `-rating`: rating_avg ↓(별점 없는 책은 뒤), rating_count ↓, customer_review_rank ↓, id ↓
    - `-pubdate`: pubdate ↓(null은 뒤), id ↓ / `title`: title ↑, id ↑ / `-customer_review_rank`: customer_review_rank ↓, pubdate ↓(null은 뒤), id ↓
  - `?page_size=`는 최대 100이다(프론트는 24를 쓴다). 목록 쿼리는 BookList에 없는 `description`, `subtitle`을 defer한다.
- `rating_avg`는 소수 1자리로 **사사오입(half-up)** 한다(3.25 → 3.3). 파이썬 `round()`의 은행가 반올림을 쓰지 않는다. 공유 `BookListSerializer`에 적용된다.
- `GET /books/autocomplete/?q=`: q의 공백을 정리하고 50자로 자른 뒤 2자 미만이면 `[]`이다. title, author에서 찾고 순위는 title 접두 > author 접두 > title 포함 > author 포함, 그다음 customer_review_rank ↓, 짧은 제목, id 순이다. 통계 annotate 없이 쿼리 1개다.
- `/books/top/`, `/books/featured/`, `/books/categories/`는 페이지네이션 없는 배열이다. featured는 `is_featured` 책을 인기순으로 최대 3권 주고, 3권보다 적으면 나머지를 인기순 책으로 채운다(중복 없음). featured가 없으면 인기 상위 3권이다.
- BookDetail: `rating_distribution`은 "1"~"5" 키가 항상 있다. `my_shelf`는 비로그인이면 null이다. `threads_count`는 숨김 스레드를 빼고 센다.
- `PUT /books/{id}/shelf/` (`books.services.upsert_shelf_entry`)
  - 새로 담으면 201, 수정하면 200이고 본문은 `ShelfOut`이다.
  - `status`는 필수다. `rating`(1~5), `started_at`, `finished_at`은 null을 받으며 null은 값을 지운다. **보내지 않은 필드는 저장된 값을 유지한다**(프론트는 네 필드를 항상 모두 보낸다).
  - 날짜는 오늘(KST `timezone.localdate()`)보다 늦을 수 없다.
  - READ: `finished_at`이 없으면 오늘 날짜를 넣는다. `started_at ≤ finished_at`은 **READ일 때만** 검사한다.
  - WISH: `finished_at`을 함께 보내면 400이다. WISH로 바꾸면 저장된 `finished_at`을 지우고 `started_at`, `rating`은 유지한다.
  - READ → READING: `finished_at`과 `rating`을 유지한다(다시 읽기). 그래서 READING은 시작일이 예전 완료일보다 늦어도 된다.
  - 규칙 위반은 400 `validation_error`이고 `details`에 필드명이 들어간다.
- 동시성: 같은 책을 처음 담는 요청 두 개가 겹치면 진 쪽의 `IntegrityError`(`unique_shelf_entry`)를 잡아 이긴 쪽 행에 대한 **수정으로 한 번 다시 적용**한다(409 대신 200). 멱등 upsert.
- `DELETE /books/{id}/shelf/`: 서재에 없으면 404다. PUT과 DELETE 모두 `transaction.atomic` 안에서 `gamification.services.on_shelf_changed(user)`를 호출한다.
- `GET /shelf/`, `GET /users/{username}/shelf/`: `?status=`는 빈 값이면 전체, 잘못된 값이면 400이다. 정렬은 updated_at ↓, id ↓이다. username은 `accounts.selectors.get_active_user_or_404`로 찾는다(정확히 일치하는 이름을 먼저 찾고, 없으면 대소문자를 무시한다. 비활성·없는 사용자는 404).
- 인덱스: `books/0002_shelf_book_rating_index`가 ShelfEntry `(book, rating)` 인덱스를 추가한다. `with_book_stats`의 서재·별점 서브쿼리가 커버링 인덱스로 처리되어, 서재 6만 건·스레드 8천 건 기준 인기순 첫 페이지가 200ms에서 42ms로 줄었다.

