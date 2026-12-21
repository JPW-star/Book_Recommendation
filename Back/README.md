# 백엔드 가이드

Django 5.2 LTS + Django REST Framework 3.16로 만든 API 서버입니다. 모든 엔드포인트는 `/api/v1/` 아래에 있고, 요청·응답 형태와 규칙의 기준은 [`docs/REFACTOR_SPEC.md`](../docs/REFACTOR_SPEC.md)입니다. 이 문서는 코드를 읽고 고치는 사람을 위한 안내입니다. 설치와 실행 순서는 [루트 README](../README.md#빠른-시작)를 보세요.

| 구분 | 사용 기술 |
|---|---|
| 런타임 | Python 3.12, Django 5.2, DRF 3.16, SQLite |
| 인증 | djangorestframework-simplejwt 5.5(토큰 블랙리스트 포함), google-auth(ID 토큰 검증) |
| 문서 | drf-spectacular (dev에서만 Swagger UI) |
| AI | openai 2.x, chromadb 1.3(로컬 영구 저장), pydantic 2(구조화 출력) |
| 도구 | pytest, pytest-django, factory-boy, ruff, coverage |

의존성은 `requirements.in`에 직접 의존성만 적고, 고정된 전체 목록은 `requirements.txt`에 둡니다. 개발 도구는 `requirements-dev.txt`에 있습니다. 패키지를 추가할 때는 `requirements.in`을 고치고 깨끗한 venv에서 설치한 뒤 `requirements.txt`를 다시 만듭니다.

## 앱 구성

| 앱 | 모델 | 책임 |
|---|---|---|
| `config` | | 설정 모듈, 루트 URL(`/api/v1/` 마운트), wsgi/asgi |
| `core` | | 페이지네이션, 공통 에러 핸들러와 `ApiError`, 권한(`IsOwnerOrReadOnly`, `IsStaff`), 쓰로틀, id 필드(`IdField`, `IdRelatedField`), `SubqueryCount`, 테스트 팩토리 |
| `accounts` | User, Follow | 가입·로그인·로그아웃·토큰 갱신, 구글 로그인, 비밀번호 변경, 내 정보·탈퇴, 공개 프로필, 팔로우, 랭킹, 사용자 통계 |
| `books` | Category, Book, ShelfEntry | 도서 목록·검색·자동완성·상세, 인기·추천 도서, 서재와 별점, 데이터 커맨드(`import_books`, `seed_demo`, `fetch_aladin`, `recategorize_books`), 카테고리 분류 규칙(`categorize.py`) |
| `threads` | Thread, ThreadLike, Comment | 스레드 CRUD, 좋아요, 댓글, 팔로잉 피드, 인기 스레드 |
| `moderation` | Report | 신고 접수, 관리자 숨김·기각·숨김 해제 |
| `gamification` | ReputationEvent, Attendance, Badge, UserBadge | 점수 원장, 랭크 계산, 배지 평가, 출석. 다른 앱이 부르는 `on_*` 훅 |
| `notifications` | Notification | `notify()`, 알림 문장(`messages.py`), 목록·읽음 처리 |
| `recommendations` | RecommendationLog, RecommendationFeedback | AI 추천 파이프라인, For You, 비슷한 책, 기록·피드백, 벡터 커맨드(`embed_books`, `vector_health`) |

`recommendations`는 안쪽이 다시 나뉩니다.

| 경로 | 역할 |
|---|---|
| `clients/` | OpenAI 채팅(`llm.py`)·임베딩(`embeddings.py`) 클라이언트. 프로세스 싱글턴이고 테스트에서 `override_clients()`로 바꿔 끼운다 |
| `retrieval/` | Chroma 벡터 저장소(`vector_store.py`), 임베딩 동기화(`indexing.py`), 후보 정리(`candidates.py`) |
| `prompts/` | 질의 확장(`expansion.py`)과 선택(`curator.py`) 프롬프트. 각각 `PROMPT_VERSION`을 가진다 |
| `services/` | `recommend.py`(파이프라인), `fallback.py`, `for_you.py`, `similar.py`, `history.py`, `context.py`(독자 정보) |
| `conf.py`, `errors.py`, `schemas.py` | 설정 값, 폴백으로 이어지는 `AIError` 계층, LLM 구조화 출력 스키마 |

### 계층 규칙

- 뷰는 권한 확인, 입력 검증, 직렬화만 합니다.
- 상태를 바꾸는 코드는 앱의 `services.py`에 둡니다. `transaction.atomic`으로 감싸고, 카운터는 `F()`로 갱신합니다.
- 목록·상세 조회 쿼리는 `selectors.py`에 둡니다. 도서 통계는 `books.selectors.with_book_stats()`처럼 서브쿼리 annotate로 붙여서 목록 길이와 상관없이 쿼리 수가 일정해야 합니다.
- 앱 사이 호출은 서비스 함수로만 합니다. Django 시그널은 쓰지 않습니다(명세 §3).
- `print`를 쓰지 않고 `logging.getLogger(__name__)`을 씁니다(ruff `T20` 규칙으로 막혀 있습니다).

## 설정 모듈

| 모듈 | 쓰는 곳 | 특징 |
|---|---|---|
| `config.settings.base` | 공통 | `Back/.env`를 읽음(이미 설정된 환경 변수가 우선). DEBUG 꺼짐, JWT·쓰로틀·AI 설정 |
| `config.settings.dev` | `manage.py` 기본값 | DEBUG 켜짐, 안전한 기본값(SECRET_KEY, ALLOWED_HOSTS, CORS), browsable API, Swagger(`/api/schema/swagger-ui/`) |
| `config.settings.test` | pytest (`pyproject.toml`) | 인메모리 SQLite, MD5 해셔, 쓰로틀 사실상 해제, 외부 키 비움, 벡터 저장소 `.pytest_vector_storage` |
| `config.settings.prod` | `wsgi.py`·`asgi.py` 기본값 | 필수 변수가 없으면 `ImproperlyConfigured`로 기동 실패. 보안 쿠키, SSL 리디렉트, HSTS, Swagger 닫힘 |

`manage.py`는 실행 전에 `Back/.env`를 읽으므로 `.env`의 `DJANGO_SETTINGS_MODULE`이 적용됩니다. `wsgi.py`/`asgi.py`는 `.env`보다 먼저 설정 모듈을 정하므로 배포 환경에서는 프로세스 환경 변수로 지정하거나 기본값(prod)을 그대로 씁니다.

## 환경 변수

`.env.example`을 `.env`로 복사해서 씁니다. 빈 값은 설정하지 않은 것으로 취급합니다.

| 변수 | 기본값 | 설명 |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.dev` (manage.py) | 설정 모듈 |
| `DJANGO_SECRET_KEY` | dev는 개발용 고정값 | prod 필수 |
| `DJANGO_ALLOWED_HOSTS` | dev: `localhost,127.0.0.1,[::1]` | 쉼표 구분. prod 필수 |
| `CORS_ALLOWED_ORIGINS` | dev: `http://localhost:5173,http://127.0.0.1:5173` | 쉼표 구분. `CSRF_TRUSTED_ORIGINS`에도 같은 값이 들어감. prod 필수 |
| `DJANGO_DB_PATH` | `Back/db.sqlite3` | SQLite 파일 경로 |
| `DJANGO_LOG_LEVEL` | `INFO` | 루트 로거 레벨 |
| `DJANGO_SECURE_SSL_REDIRECT` | `true` | prod에서만 사용 |
| `DJANGO_SECURE_HSTS_SECONDS` | `0` | prod에서만 사용 |
| `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS` | `false` | prod에서만 사용 |
| `DJANGO_NUM_PROXIES` | `0` | 앞단의 신뢰할 수 있는 리버스 프록시 수. 0이면 `REMOTE_ADDR`만 쓰고 `X-Forwarded-For`를 무시. nginx 한 대 뒤라면 1. 음수면 기동 실패 |
| `OPENAI_API_KEY` | 없음 | 없으면 AI 추천이 폴백으로 동작 (`settings.AI_OPENAI_API_KEY`) |
| `OPENAI_BASE_URL` | 없음 | SSAFY GMS 프록시 주소 등. 비우면 OpenAI 기본 주소 |
| `AI_CHAT_MODEL` | `gpt-4o-mini` | 질의 확장·선택 모델 |
| `AI_EMBEDDING_MODEL` | `text-embedding-3-small` | 바꾸면 `embed_books --rebuild` 필요 |
| `AI_VECTOR_DIR` | `Back/vector_storage` | Chroma 저장 경로 |
| `AI_COLLECTION` | `books_v2` | Chroma 컬렉션 이름 |
| `AI_TIMEOUT` | `20` | OpenAI 호출 타임아웃(초). 질의 확장은 최대 10초 |
| `AI_MAX_RETRIES` | `1` | OpenAI 재시도 횟수. 질의 확장은 0 |
| `AI_CANDIDATES` | `20` | LLM에 넘기는 후보 수 |
| `GOOGLE_CLIENT_ID` | 없음 | 없으면 구글 로그인 비활성(`/auth/config/`가 null, `/auth/google/`은 503) |
| `ALADIN_TTB_KEY` | 없음 | `fetch_aladin` 전용 |

## 관리 커맨드

`Back/`에서 `python manage.py <커맨드> --help`로 전체 옵션을 볼 수 있습니다.

| 커맨드 | 주요 옵션 | 하는 일 |
|---|---|---|
| `import_books [path]` | `path` 기본 `fixtures/master_data.json`, `--featured 99,3892,777`(원본 JSON의 pk, 빈 문자열이면 바꾸지 않음), `--batch-size 500`, `--keep-categories` | 원본 JSON을 정제(HTML 엔티티, 공백, 고해상도 표지)하고 카테고리를 재분류해 isbn13 기준으로 upsert. 굿즈는 건너뜀. 다시 실행해도 안전 |
| `recategorize_books` | `--apply` | 이미 들어 있는 도서에 현재 카테고리 규칙(`books/categorize.py`)을 다시 적용. 옵션 없이 실행하면 바뀔 내용만 보여 주고, `--apply`를 붙여야 저장 |
| `seed_demo` | `--force` | 데모 사용자 5명(`demo1234!`), staff `admin`(`admin1234!`), 서재·스레드·댓글·좋아요·팔로우·신고 1건. DEBUG가 아니면 `--force` 없이는 거부. 도서가 먼저 있어야 함 |
| `fetch_aladin` | `--query-type`(기본 Bestseller BlogBest ItemEditorChoice ItemNewSpecial), `--months YYYY-MM:YYYY-MM`, `--pages 20`, `--target 0`, `--sleep 0.2`, `--timeout 10`, `--output fixtures/aladin_raw.json` | 알라딘 Open API로 도서 목록을 받아 `import_books` 입력 형식으로 저장. `ALADIN_TTB_KEY` 필요. 키는 출력에서 가림 |
| `embed_books` | `--dry-run`, `--rebuild`, `--batch-size 100` | 도서 임베딩을 Chroma에 증분 저장(내용 해시 비교, 삭제된 책 정리). 다른 모델로 만든 컬렉션은 `--rebuild` 없이는 거부. 서버를 끈 상태에서 실행 |
| `vector_health` | `--strict`, `--show 10` | 벡터 수, 모델 일치, 벡터 없는 책·내용이 바뀐 책·고아 벡터 점검. API 호출 없음. `--strict`면 문제가 있을 때 실패로 끝남 |
| `flushexpiredtokens` | | simplejwt 기본 커맨드. 만료된 refresh 토큰과 블랙리스트 행 정리 |

카테고리는 소설, 시/에세이, 경제/경영, 자기계발, 인문/사회/역사, 과학/IT, 어린이/청소년, 만화/웹툰, 수험서/자격증, 기타 10개입니다. 분류 우선순위는 만화 > 수험서 > 알라딘 분류 경로 > 기존 카테고리 > 기타입니다. 원본 데이터는 시집과 비소설 상당수를 '소설'로 분류해 두었기 때문에, 알라딘 분류 경로가 없고 원본 라벨이 '소설'이면 제목·출판사·설명의 키워드로 다시 판단합니다. 규칙은 `books/categorize.py`에 순수 함수로 있고, 결과를 다시 넣어도 같은 값이 나오므로 `recategorize_books`는 여러 번 실행해도 결과가 같습니다. 세부 규칙은 명세 §5와 `categorize.py` 상단 주석을 보세요.

## API 개요

권한 표기: 공개 / 로그인 / 작성자 / staff. 요청·응답 필드는 명세의 해당 절을 보세요.

| 영역 | 엔드포인트 | 권한 | 명세 |
|---|---|---|---|
| 인증 | `POST /auth/register/`, `/auth/login/`, `/auth/token/refresh/`, `/auth/logout/`, `/auth/google/` | 공개 | §4.2 |
| | `GET /auth/config/` (`{google_client_id}`, 미설정이면 null) | 공개 | §4.2 |
| | `POST /auth/password/change/` | 로그인 | §4.2 |
| 사용자 | `GET·PATCH·DELETE /users/me/` | 로그인 | §4.3 |
| | `GET /users/ranking/`, `/users/{username}/`, `/users/{username}/followers/`, `/followings/`, `/threads/`, `/shelf/`, `/stats/` | 공개 | §4.3 |
| | `POST·DELETE /users/{username}/follow/` | 로그인 | §4.3 |
| 도서 | `GET /books/`, `/books/autocomplete/`, `/books/categories/`, `/books/top/`, `/books/featured/`, `/books/{id}/`, `/books/{id}/similar/` | 공개 | §4.4, §8.1 |
| 서재 | `PUT·DELETE /books/{id}/shelf/`, `GET /shelf/` | 로그인 | §4.4, §8.1 |
| 스레드 | `GET /threads/`, `/threads/top/`, `/threads/{id}/`, `/threads/{id}/comments/` | 공개 | §4.5 |
| | `POST /threads/`, `POST·DELETE /threads/{id}/like/`, `POST /threads/{id}/comments/` | 로그인 | §4.5 |
| | `PATCH·DELETE /threads/{id}/`, `PATCH·DELETE /comments/{id}/` | 작성자(삭제는 staff도) | §4.5 |
| 알림 | `GET /notifications/`, `/notifications/unread-count/`, `POST /notifications/{id}/read/`, `/notifications/read-all/` | 로그인 | §4.6 |
| 신고 | `POST /reports/` | 로그인 | §4.7 |
| 모더레이션 | `GET /moderation/reports/`, `POST /moderation/reports/{id}/resolve/`, `/moderation/{thread\|comment}/{id}/unhide/` | staff | §4.7 |
| 추천 | `GET /recommendations/options/` | 공개 | §4.8 |
| | `POST /recommendations/`, `GET /recommendations/history/`, `/recommendations/for-you/`, `POST /recommendations/{id}/feedback/` | 로그인 | §4.8 |
| | `GET /recommendations/health/` | staff | §4.8 |

`POST /recommendations/`와 추천 기록의 각 항목에는 `fallback_reason`이 있습니다. `source`가 `AI`면 null이고, 폴백이면 아래 값 중 하나입니다. 내부 예외 이름이나 메시지는 응답에 넣지 않고 로그에만 남깁니다.

| 값 | 의미 |
|---|---|
| `not_configured` | 키 없음, 벡터 컬렉션 없음·비어 있음, 임베딩 모델 불일치. 다시 시도해도 같음 |
| `unavailable` | 타임아웃, API 오류, 응답 해석 실패, 예상하지 못한 예외. 다시 시도하면 될 수 있음 |
| `no_candidates` | 서재·작성·비선호 도서를 빼고 나니 후보가 없음 |
| `partial` | AI가 1~2권만 골라 나머지를 인기 도서로 채움 |

dev 서버에서는 `http://127.0.0.1:8000/api/schema/swagger-ui/`에서 전체 스키마를 볼 수 있습니다.

## 응답 형태

목록은 DRF 페이지 번호 방식입니다. `?page=`, `?page_size=`(기본 20, 최대 100)를 받습니다.

```json
{"count": 123, "next": "http://.../api/v1/books/?page=2", "previous": null, "results": [...]}
```

`/books/categories/`, `/books/top/`, `/books/featured/`, `/threads/top/`, `/books/{id}/similar/`, `/recommendations/for-you/`, `/books/autocomplete/`는 페이지네이션 없는 배열입니다.

에러는 `core.exceptions.handler`가 한 가지 형태로 바꿉니다. 500 응답에는 예외 문자열을 넣지 않고 traceback은 로그로 남깁니다.

```json
{"code": "validation_error", "message": "입력값을 확인해 주세요.", "details": {"email": ["이미 사용 중인 이메일입니다."]}}
```

| code | 상태 | 비고 |
|---|---|---|
| `validation_error` | 400 | `details`에 필드별 메시지 목록. 필드가 없는 오류는 `non_field_errors` |
| `not_authenticated`, `authentication_failed`, `token_not_valid` | 401 | |
| `invalid_credentials` | 401 | 로그인 실패 |
| `permission_denied` | 403 | 남의 리소스 수정·삭제 등 |
| `account_inactive` | 403 | 비활성 계정의 구글 로그인 |
| `not_found` | 404 | 숨김 처리된 리소스를 일반 사용자가 볼 때도 404 |
| `method_not_allowed` | 405 | 예: 스레드 `PUT` |
| `conflict` | 409 | unique 제약 위반(`IntegrityError`)도 여기로 바뀜. 중복 신고, 이미 처리된 신고 |
| `email_conflict` | 409 | 같은 이메일의 로컬 계정이 있는 구글 로그인 |
| `throttled` | 429 | 메시지에 남은 대기 시간 |
| `invalid_google_token`, `cannot_follow_self`, `own_content` | 400 | 도메인 오류 |
| `google_login_disabled`, `google_unavailable` | 503 | 구글 설정 없음, 구글 공개키 조회 실패 |
| `server_error` | 500 | |

도메인 오류는 `raise ApiError("code", "한국어 메시지", status_code=..., details=None)`로, 409는 `Conflict()`로 냅니다.

## 인증

- `DEFAULT_AUTHENTICATION_CLASSES`는 `JWTAuthentication` 하나입니다. 세션 인증은 Django admin에서만 씁니다. 기본 권한은 `IsAuthenticatedOrReadOnly`입니다.
- 로그인·가입·구글 로그인은 `{access, user: Me}`를 돌려주고 refresh 토큰은 `refresh_token` 쿠키(HttpOnly, SameSite=Lax, Path=`/api/v1/auth/`, prod에서 Secure)로만 내려갑니다. refresh 토큰은 JSON 본문에 넣지 않습니다. 쿠키 처리는 `accounts/tokens.py`에 모여 있습니다.
- access 15분, refresh 7일입니다. `POST /auth/token/refresh/`는 매번 refresh를 회전하고 이전 토큰을 블랙리스트에 넣습니다. 같은 쿠키로 거의 동시에 들어온 갱신 요청은 30초 유예 시간 동안 같은 새 토큰 쌍을 받습니다(캐시 사용). 이미 회전된 토큰으로 온 401은 브라우저의 더 새 쿠키를 지우지 않도록 쿠키를 그대로 둡니다.
- `/auth/*` 뷰는 `authentication_classes = []`입니다. 만료된 Bearer 헤더가 붙어 있어도 로그인과 갱신이 막히지 않습니다.
- 로그아웃은 refresh를 블랙리스트에 넣고 쿠키를 지웁니다. 비밀번호 변경은 그 사용자의 refresh 토큰을 모두 블랙리스트에 넣고 현재 세션에 새 쿠키를 줍니다.
- username과 email은 대소문자를 무시하고 유일하며 로그인도 대소문자를 무시합니다. `me`, `ranking`, `admin` 등 라우트와 겹치는 예약어는 가입할 수 없습니다.
- 구글 로그인은 `google.oauth2.id_token.verify_oauth2_token`으로 ID 토큰을 검증하고(`accounts/google.py`) `sub`로 계정을 찾습니다. `email_verified`가 아니면 거부합니다. 같은 이메일의 로컬 계정이 연결되지 않은 채 있으면 409이고, 새 계정은 `set_unusable_password()`로 만듭니다. 구글 전용 계정은 기존 비밀번호 없이 처음 비밀번호를 정할 수 있고, 탈퇴할 때는 비밀번호 대신 `{confirm: "탈퇴"}`를 보냅니다.
- 로그인, 구글 로그인, 가입, `GET /users/me/`에서 출석을 기록합니다(KST 하루 1회).

## 쓰로틀

비율은 `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`에 있고 test 설정에서는 사실상 꺼져 있습니다. IP는 DRF `get_ident`가 `DJANGO_NUM_PROXIES`에 맞춰 판단합니다.

| scope | 비율 | 기준 | 적용 |
|---|---|---|---|
| `anon` | 60/min | IP | 비로그인 요청 전체 |
| `user` | 120/min | 사용자 | 로그인 요청 전체 |
| `login` | 10/min | IP | `/auth/login/`, `/auth/google/` |
| `login_failure` | 10/hour | username(정규화 후 해시) | 로그인 실패만 센다. 여러 IP에서 한 계정을 노리는 대입 공격 방지. 성공하면 그 시도를 돌려줌 |
| `register` | 5/hour | IP | `/auth/register/` |
| `ai` | 20/hour | 사용자 | `POST /recommendations/` |

`/auth/config/`는 쓰로틀이 없고 5분 동안 캐시할 수 있습니다. 쓰로틀 카운터와 refresh 유예 시간은 Django 캐시에 저장되는데 기본 설정은 프로세스별 LocMemCache입니다. 워커를 여럿 띄우는 배포라면 공유 캐시를 설정해야 정확히 동작합니다.

## 테스트

```bash
pytest -q                                  # 전체
pytest threads -q                          # 앱 하나
pytest -k "shelf and not commands" -q      # 이름으로 고르기
coverage run -m pytest -q && coverage report
```

- 테스트는 앱마다 `<app>/tests/test_*.py`에 둡니다. 버그를 고치면 회귀 테스트를 함께 추가합니다.
- 팩토리는 `core/testing/factories.py`에 모든 모델 것이 있습니다(`UserFactory`, `StaffUserFactory`, `GoogleUserFactory`, `BookFactory`, `ShelfEntryFactory`, `ThreadFactory`, `CommentFactory`, `ReportFactory`, `NotificationFactory`, `RecommendationLogFactory` 등). 기본 비밀번호는 `DEFAULT_PASSWORD = "testpass123!"`입니다.
- `Back/conftest.py` 픽스처: `api_client`(비로그인), `user`, `other_user`, `staff_user`, `auth_client`·`staff_client`(Bearer 헤더를 단 `APIClient`, `client.user`로 사용자 접근), 헬퍼 `make_auth_client(user)`. 모든 테스트 전후로 캐시를 비워 쓰로틀 카운터가 섞이지 않습니다.
- `recommendations/tests/conftest.py`는 모든 추천 테스트에 빈 임시 Chroma 컬렉션과 "키 없음" 클라이언트를 자동으로 끼웁니다. AI 경로를 시험할 때는 `fake_llm`, `fake_embedder`, `index_books` 픽스처를 씁니다. 네트워크와 저장소의 `vector_storage/`에는 닿지 않습니다.
- 목록 API는 쿼리 수가 데이터 양과 무관한지 검사합니다. 적은 데이터와 많은 데이터에서 쿼리 수가 같고 상한을 넘지 않아야 합니다.

  ```python
  def test_thread_list(api_client, django_assert_max_num_queries):
      make_threads(3)
      small = count_queries(api_client, url)
      make_threads(17)
      with django_assert_max_num_queries(MAX_LIST_QUERIES):
          api_client.get(url)
      assert count_queries(api_client, url) == small
  ```

- 린트와 포맷은 ruff 하나로 합니다(줄 길이 100). `ruff check .`, `ruff format .`. 마이그레이션 누락은 `python manage.py makemigrations --check --dry-run`으로 확인합니다.

## 새 엔드포인트 추가 체크리스트

1. 명세(`docs/REFACTOR_SPEC.md` §4)에 경로, 권한, 요청·응답 형태, 에러 코드를 먼저 적습니다.
2. 모델을 바꿨다면 `makemigrations`로 마이그레이션을 만들고 admin에 등록합니다(`__str__` 포함).
3. 쓰기 로직은 `services.py`에 `transaction.atomic`으로, 조회는 `selectors.py`에 `select_related`/`prefetch_related`/annotate로 작성합니다. 점수·배지가 걸리면 `gamification.services`의 훅을, 알림이 필요하면 `notifications.services.notify()`를 같은 트랜잭션에서 호출합니다(삭제 훅은 `.delete()` 전에).
4. 입력은 serializer로 검증합니다. 클라이언트가 보내는 id는 `core.fields.IdField`/`IdRelatedField`를 써서 범위를 벗어난 값이 500이 되지 않게 합니다. 응답 serializer는 내부 필드(이메일 등)를 노출하지 않는지 확인합니다.
5. 뷰에 `permission_classes`, 필요하면 `throttle_classes`를 지정하고, 도메인 오류는 `ApiError`로 냅니다. 목록이면 기본 페이지네이션을 그대로 씁니다.
6. 앱 `urls.py`의 해당 리스트(`books_urlpatterns` 등)에 이름을 붙여 추가합니다. `config/urls.py`가 `/api/v1/<prefix>/`에 마운트합니다. `users/<username>/...`처럼 고정 경로와 겹치면 순서를 확인합니다.
7. `@extend_schema`로 스키마를 적고 `python manage.py spectacular --validate --fail-on-warn --file schema.yml`로 확인합니다(생성된 파일은 지웁니다).
8. 성공, 권한(비로그인·남의 리소스·staff), 검증 실패, 404, 쿼리 수 테스트를 씁니다.
9. `ruff check .`, `ruff format .`, `pytest -q`를 통과시킵니다. 프론트에서 쓰는 API라면 `Front/ssafy-book/src/api/`의 모듈도 함께 고칩니다.
