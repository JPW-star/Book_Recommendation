# Book the Garden

책을 찾고, 읽고, 기록하고, 이야기하는 독서 커뮤니티입니다. 알라딘 도서 데이터 약 1만 권을 바탕으로 도서를 탐색하고 서재에 담아 별점을 남길 수 있고, 다른 독자의 독서 기록(스레드)에 댓글과 좋아요를 달며 팔로우할 수 있습니다. 활동에 따라 평판 점수와 랭크, 배지가 쌓이고, OpenAI 임베딩과 LLM을 이용한 AI 추천이 취향에 맞는 책을 골라 줍니다. 백엔드는 Django REST Framework, 프론트엔드는 Vue 3 + Vite로 만들었습니다.

API 계약과 설계 결정은 [`docs/REFACTOR_SPEC.md`](docs/REFACTOR_SPEC.md)에, 이번 리팩토링의 배경과 변경 내역은 [`docs/REFACTOR_REPORT.md`](docs/REFACTOR_REPORT.md)에 있습니다.

## 구현된 기능

| 영역 | 내용 |
|---|---|
| 회원·인증 | 아이디/이메일 가입, 로그인, 로그아웃, 비밀번호 변경, 회원 탈퇴. JWT access 토큰(15분)은 프론트 메모리에만 두고 refresh 토큰(7일)은 httpOnly 쿠키로 보관하며 갱신할 때마다 회전·블랙리스트 처리합니다. 구글 로그인은 Google Identity Services ID 토큰을 서버에서 검증합니다. |
| 도서 | 목록·다중 키워드 검색·카테고리 필터·정렬 5종, 자동완성, 인기 도서, 메인 추천 도서, 상세(별점 평균과 1~5점 분포, 이 책의 스레드) |
| 서재 | 읽고 싶은(WISH) / 읽는 중(READING) / 다 읽음(READ) 상태와 별점 1~5, 시작일·완료일. 예전 '도서 좋아요'는 서재의 WISH로 통합했습니다. |
| 커뮤니티 | 스레드(독서 기록) 작성·수정·삭제, 댓글, 좋아요, 팔로우, 최신/인기/팔로잉 피드, 인기 스레드 |
| 알림 센터 | 팔로우·좋아요·댓글·레벨업·배지 획득·콘텐츠 숨김 알림, 헤더 알림 벨(60초 폴링), 레벨업·배지 축하 모달 |
| 평판·랭크·배지 | 점수 원장 기반 평판(스레드 +10, 댓글 +3, 출석 +5, 받은 좋아요 +1), 랭크 5단계(씨앗·새싹·잎새·꽃봉오리·꽃), 배지 7종, KST 기준 하루 1회 출석, 랭킹 |
| 신고·모더레이션 | 스레드·댓글 신고, 관리자 화면에서 숨기기·기각·숨김 해제, 숨김 시 작성자에게 알림 |
| AI 추천 | 분야·분위기·난이도·추가 요청으로 3권 추천(벡터 검색 + LLM 선택), AI가 실패하면 인기 도서로 채우고 `fallback_reason`으로 이유를 알려 줍니다. 추천 기록과 👍/👎 피드백, 서재·스레드 기반 For You, 비슷한 책 |
| 통계 | 프로필의 활동 히트맵, 월별 완독 수, 장르 분포, 서재 상태별 개수 |

## 빠른 시작

### 백엔드

Python 3.12가 필요합니다.

```bash
cd Back
python -m venv venv
source venv/Scripts/activate          # macOS/Linux: source venv/bin/activate, PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env                  # 값은 비워 둬도 개발 서버는 뜬다
python manage.py migrate
python manage.py import_books fixtures/master_data.json
python manage.py seed_demo            # 데모 데이터 (DEBUG=True일 때만)
python manage.py runserver            # http://127.0.0.1:8000
```

이미 도서를 넣어 둔 DB에 바뀐 카테고리 분류 규칙만 다시 적용하려면 `python manage.py recategorize_books`로 바뀔 내용을 확인한 뒤 `--apply`를 붙여 저장합니다.

`manage.py`는 기본으로 `config.settings.dev`를 씁니다. Windows 콘솔에서 커맨드 출력의 한글이나 이모지가 깨지면 `PYTHONUTF8=1`을 설정하고 실행하세요.

`seed_demo`는 여러 번 실행해도 안전하며 아래 계정을 만듭니다. 서재, 스레드, 댓글, 좋아요, 팔로우, 대기 중인 신고 1건도 함께 생깁니다.

| 아이디 | 비밀번호 | 비고 |
|---|---|---|
| `minji`, `seojun`, `jiwoo`, `hayoon`, `doyun` | `demo1234!` | 일반 사용자 |
| `admin` | `admin1234!` | staff·superuser (신고 관리, Django admin) |

개발 서버에서는 Swagger UI(`http://127.0.0.1:8000/api/schema/swagger-ui/`)와 DRF browsable API를 쓸 수 있습니다.

### 프론트엔드

Node 22(`^22.13.0`) 이상이 필요합니다.

```bash
cd Front/ssafy-book
npm ci
npm run dev                           # http://localhost:5173
```

브라우저는 `http://localhost:5173`으로 접속합니다. Vite 개발 서버가 `/api` 요청을 `http://127.0.0.1:8000`으로 프록시하므로 브라우저 입장에서는 API와 화면이 같은 오리진이고, refresh 쿠키가 별도 설정 없이 동작합니다. 그래서 `VITE_API_BASE_URL`은 개발 중에 비워 둡니다. API 주소를 직접 지정한다면 화면과 같은 호스트명을 써야 합니다. 예를 들어 화면은 `localhost`, API는 `127.0.0.1`이면 서로 다른 사이트로 취급되어 refresh 쿠키가 전송되지 않고, 새로고침할 때마다 로그아웃됩니다.

## AI 기능 켜기

API 키가 없어도 앱은 정상 동작합니다. 이때 `POST /api/v1/recommendations/`는 200과 함께 `source: "FALLBACK"`, `fallback_reason: "not_configured"`로 인기 도서 3권을 돌려주고, 비슷한 책과 For You는 같은 카테고리 인기순으로 대체됩니다.

1. `Back/.env`에 키를 넣습니다. SSAFY GMS 프록시를 쓰면 `OPENAI_BASE_URL`에 프록시 주소를, OpenAI를 직접 쓰면 비워 둡니다.
   ```
   OPENAI_API_KEY=...
   OPENAI_BASE_URL=...
   ```
2. API 서버를 끕니다. Chroma 로컬 모드는 한 프로세스만 쓰도록 되어 있습니다.
3. 바뀔 내용을 먼저 확인한 뒤 임베딩을 만듭니다. 내용 해시로 증분 갱신하므로 다시 실행해도 바뀐 책만 처리합니다.
   ```bash
   python manage.py embed_books --dry-run
   python manage.py embed_books
   python manage.py vector_health --strict    # 누락·변경·고아 벡터나 모델 불일치가 있으면 실패
   ```
4. 서버를 다시 켭니다. staff 계정으로 `GET /api/v1/recommendations/health/`를 호출하면 벡터 수와 모델 설정을 확인할 수 있습니다.

`AI_EMBEDDING_MODEL`을 바꾸면 기존 컬렉션과 모델이 달라 추천이 폴백으로 동작합니다. 이 경우 `python manage.py embed_books --rebuild`로 다시 만듭니다. 비슷한 책과 For You는 저장된 임베딩만 쓰므로, 벡터를 한 번 만들어 두면 키 없이도 동작합니다.

## Google 로그인 설정

클라이언트 secret은 쓰지 않습니다. 프론트가 받은 ID 토큰(credential)을 백엔드가 `GOOGLE_CLIENT_ID`로 검증합니다.

1. Google Cloud Console에서 OAuth 2.0 클라이언트 ID(웹 애플리케이션)를 만듭니다.
2. 승인된 JavaScript 원본에 프론트 주소를 넣습니다. 개발은 `http://localhost:5173`(127.0.0.1로 접속한다면 `http://127.0.0.1:5173`도), 운영은 실제 프론트 도메인입니다. 리디렉션 URI는 필요 없습니다.
3. `Back/.env`에 `GOOGLE_CLIENT_ID=<...>.apps.googleusercontent.com`을 넣고 서버를 다시 시작합니다.

프론트는 `GET /api/v1/auth/config/`의 `google_client_id`로 버튼을 그리므로 프론트에는 설정할 것이 없습니다(`VITE_GOOGLE_CLIENT_ID`는 더 이상 쓰지 않습니다). 값이 비어 있으면 구글 버튼이 숨겨지고 `/auth/google/`은 503 `google_login_disabled`를 돌려줍니다.

계정은 구글 `sub`로 식별하고 `email_verified`가 필요합니다. 같은 이메일의 로컬 계정이 이미 있으면 자동으로 연결하지 않고 409 `email_conflict`를 줍니다. 남의 이메일로 미리 가입해 둔 계정에 구글 로그인이 붙는 것을 막기 위해서입니다.

## 프로젝트 구조

```
Back/
  config/            설정(settings/base·dev·test·prod), 루트 URL, wsgi/asgi
  core/              공통 페이지네이션, 에러 형식, 권한, 쓰로틀, id 필드, 테스트 팩토리
  accounts/          User·Follow, 가입·로그인·JWT·구글, 내 정보, 프로필, 랭킹, 통계
  books/             Category·Book·ShelfEntry, 도서 목록·상세·서재, 데이터 커맨드
  threads/           Thread·ThreadLike·Comment, 스레드·댓글·좋아요
  moderation/        Report, 신고 접수와 관리자 처리
  gamification/      ReputationEvent·Attendance·Badge·UserBadge, 점수·랭크·배지 규칙
  notifications/     Notification, 알림 생성·문장·읽음 처리
  recommendations/   AI 추천(clients·retrieval·prompts·services), 기록·피드백, 벡터 커맨드
  fixtures/          master_data.json (import_books 입력)
Front/ssafy-book/src/
  api/               axios 인스턴스(http.js)와 도메인별 API 모듈
  stores/            auth, notifications, books, ui (Pinia)
  composables/       목록·무한 스크롤·토스트·확인창·구글 로그인 등 재사용 로직
  router/            라우트 정의와 인증 가드
  components/        common·layout 공용 컴포넌트와 도메인별 컴포넌트
  views/             라우트 화면 (home, books, threads, profile, auth, settings, ai, notifications, admin, errors)
  assets/styles/     디자인 토큰(tokens.css), 기본 스타일, 유틸리티 클래스
  utils/             포맷터, 상수, 안전한 리다이렉트, DOM 헬퍼
docs/                리팩토링 명세서·보고서, 학습 노트
.github/workflows/   CI (백엔드 ruff·pytest, 프론트 lint·vitest·build)
```

백엔드와 프론트엔드의 자세한 내용은 [`Back/README.md`](Back/README.md), [`Front/ssafy-book/README.md`](Front/ssafy-book/README.md)를 보세요.

## 아키텍처 요약

### 요청 흐름

```
urls -> views (권한, 입력 검증, 응답 직렬화)
          -> services  (상태 변경. transaction.atomic 안에서 처리하고 카운터는 F()로 갱신)
          -> selectors (조회. select_related/prefetch_related와 annotate로 고정 쿼리 수)
               -> models
```

뷰는 얇게 두고, 쓰기는 각 앱의 `services.py`, 읽기는 `selectors.py`에 모읍니다. 목록 API는 목록 길이와 상관없이 쿼리 수가 일정해야 하며 테스트에서 이를 검사합니다. 모든 API는 `/api/v1/` 아래에 있고 에러는 `{code, message, details}` 한 가지 형태로 돌아옵니다.

### 시그널 대신 서비스 호출

Django 시그널은 쓰지 않습니다. 스레드 작성, 댓글, 좋아요, 팔로우, 서재 변경 같은 동작이 일어나면 뷰나 서비스가 같은 트랜잭션 안에서 `gamification.services.on_*` 훅을 직접 호출합니다. 호출 순서가 코드에 드러나고, 픽스처를 불러올 때 점수가 쌓이는 문제도 생기지 않습니다.

### 점수 원장

평판 점수는 `ReputationEvent` 원장에 한 줄씩 기록되고 `(user, kind, object_id)`가 유니크합니다. 같은 대상으로 두 번 지급할 수 없으므로 글을 썼다 지우기를 반복하거나 좋아요를 눌렀다 취소해도 점수가 늘지 않습니다. 삭제나 좋아요 취소 시에는 해당 행을 지우고 점수를 회수하며, 스레드를 지우면 그 스레드가 받은 좋아요와 달린 댓글 점수도 함께 회수됩니다. 랭크는 점수가 줄어도 내려가지 않고, 배지는 회수하지 않습니다.

### 알림

`notifications.services.notify()` 하나로 만듭니다. 팔로우·좋아요·댓글 알림은 뷰가, 레벨업·배지 알림은 gamification 서비스가, 숨김 알림은 모더레이션 서비스가 호출합니다. 자기 행동으로는 알림이 생기지 않고, 읽지 않은 같은 팔로우·좋아요 알림이 있으면 새로 만들지 않습니다. 알림 문장은 서버가 만들어 `message`로 내려 줍니다. 프론트는 읽지 않은 수를 60초마다 가져오고, 새 레벨업·배지 알림이 있으면 축하 모달을 띄웁니다.

### 인증 흐름

```mermaid
sequenceDiagram
    participant B as 브라우저 (Vue)
    participant A as Django API
    B->>A: POST /auth/login/ {username, password}
    A-->>B: 200 {access, user} + Set-Cookie refresh_token (HttpOnly, SameSite=Lax, Path=/api/v1/auth/)
    Note over B: access는 Pinia 메모리에만 보관
    B->>A: GET /users/me/ (Authorization: Bearer access)
    A-->>B: 200 Me
    B->>A: 아무 요청 (access 만료)
    A-->>B: 401
    B->>A: POST /auth/token/refresh/ (쿠키, 탭 안에서는 한 번만)
    A-->>B: 200 {access} + 회전된 refresh 쿠키 (이전 토큰은 블랙리스트)
    B->>A: 원래 요청 재시도
    Note over B,A: 새로고침하면 앱 시작 시 refresh로 세션을 복원한다
```

토큰과 개인정보는 localStorage에 저장하지 않습니다. 여러 탭이 동시에 갱신해도 서버가 짧은 유예 시간 동안 같은 새 토큰 쌍을 돌려주고, 프론트는 Web Locks로 탭 사이 갱신을 직렬화합니다. 로그아웃은 refresh 토큰을 블랙리스트에 넣고 다른 탭에도 알립니다. 비밀번호를 바꾸면 그 사용자의 모든 refresh 토큰이 무효가 됩니다.

### 추천 파이프라인

1. 입력 검증: 분야(id 또는 전체), 분위기·난이도 코드, 추가 요청 300자 이하
2. 유료 호출 전에 키, 벡터 컬렉션, 임베딩 모델 일치를 확인하고 하나라도 문제면 바로 폴백
3. 템플릿으로 검색 질의를 만들고, 추가 요청이 있을 때만 LLM으로 질의를 확장(캐시, 짧은 타임아웃)
4. 질의를 임베딩해 벡터 검색. 같은 카테고리에 가중치를 주고 결과가 모자라면 범위를 넓힘
5. 이미 서재에 있거나 스레드를 쓴 책, 👎한 책, 그 판본 중복을 빼고 후보 20권으로 정리
6. LLM이 구조화 출력으로 3권과 추천 이유를 고름. 후보 id만 인정
7. 부족하면 같은 카테고리 인기 도서로 채우고 `source: "FALLBACK"`과 `fallback_reason`(`not_configured`, `unavailable`, `no_candidates`, `partial`)을 기록

사용자 입력과 도서 텍스트는 이스케이프한 데이터 블록으로만 프롬프트에 들어가고, 예외 문자열은 응답에 나가지 않습니다. 비슷한 책과 For You는 저장된 임베딩만 쓰고 LLM은 부르지 않습니다.

## 테스트와 품질

```bash
# 백엔드 (Back/)
pytest -q
ruff check .
ruff format --check .
python manage.py makemigrations --check --dry-run
python manage.py spectacular --validate --fail-on-warn --file schema.yml && rm schema.yml   # OpenAPI 스키마 검증

# 프론트엔드 (Front/ssafy-book/)
npm run lint
npm run test
npm run build
```

`.github/workflows/ci.yml`이 `master`, `develop` push와 모든 PR에서 백엔드(ruff check, ruff format --check, makemigrations --check, pytest)와 프론트엔드(lint, vitest, build)를 돌립니다. 스키마 검증은 CI에 없으니 API를 바꿨다면 로컬에서 확인하세요.

## 배포 시 주의

- 설정 모듈은 `config.settings.prod`입니다. `wsgi.py`와 `asgi.py`는 기본값이 prod이고 `DEBUG`는 항상 꺼져 있습니다. Swagger와 browsable API도 prod에서는 열리지 않습니다.
- prod에서 필수인 환경 변수가 없으면 서버가 뜨지 않습니다.

  | 변수 | 필수 | 설명 |
  |---|---|---|
  | `DJANGO_SECRET_KEY` | 예 | 새로 생성한 긴 무작위 값 |
  | `DJANGO_ALLOWED_HOSTS` | 예 | API 호스트 목록(쉼표 구분) |
  | `CORS_ALLOWED_ORIGINS` | 예 | 프론트 오리진. CSRF 신뢰 오리진으로도 쓰임 |
  | `DJANGO_NUM_PROXIES` | 프록시 뒤라면 | 앞단의 신뢰할 수 있는 리버스 프록시 수(아래 참고) |
  | `DJANGO_SECURE_SSL_REDIRECT` | 아니오 | 기본 `true` |
  | `DJANGO_SECURE_HSTS_SECONDS`, `DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS` | 아니오 | 기본 `0`, `false` |
  | `DJANGO_DB_PATH`, `DJANGO_LOG_LEVEL` | 아니오 | SQLite 경로, 로그 레벨 |
  | `GOOGLE_CLIENT_ID`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `AI_*` | 아니오 | 기능을 켤 때 |

- refresh 쿠키는 `SameSite=Lax`, `Secure`, `Path=/api/v1/auth/`입니다. 프론트와 API가 같은 사이트(등록 가능한 도메인이 같음)에 있어야 쿠키가 전송됩니다. 가장 간단한 구성은 한 도메인에서 빌드된 프론트를 서빙하고 `/api`만 Django로 넘기는 것입니다. API를 같은 사이트의 다른 서브도메인에 둔다면 `VITE_API_BASE_URL`과 `CORS_ALLOWED_ORIGINS`를 맞춰 설정합니다. 서로 다른 사이트로 나누면 로그인이 유지되지 않습니다.
- `DJANGO_NUM_PROXIES`는 클라이언트 IP를 판단하는 기준이고 쓰로틀이 이 IP를 씁니다. 기본값 0은 `REMOTE_ADDR`만 보고 위조 가능한 `X-Forwarded-For`를 무시합니다(개발 환경). nginx 한 대 뒤라면 1로 둡니다. 실제보다 크게 잡으면 클라이언트가 헤더를 위조해 쓰로틀을 피할 수 있고, 프록시 뒤에서 0으로 두면 모든 사용자가 프록시 IP 하나로 묶여 함께 제한됩니다. 프록시는 `X-Forwarded-Proto`도 넘겨야 합니다.
- 기본 캐시는 프로세스별 LocMemCache입니다. 워커가 여럿이면 쓰로틀 카운터와 refresh 유예 시간이 워커마다 따로 계산되므로 Redis 같은 공유 캐시를 설정하는 것이 좋습니다.
- Chroma 벡터 DB는 로컬 단일 프로세스 모드입니다. `embed_books`는 서버를 멈춘 상태에서 돌리거나 끝난 뒤 재시작합니다.
- 정적 파일은 `python manage.py collectstatic`으로 모읍니다(admin용). 토큰 블랙리스트 테이블은 `python manage.py flushexpiredtokens`로 주기적으로 정리합니다.
- `.env`와 `.env.local`은 커밋하지 않습니다(`.gitignore`에 포함). 예시는 값이 빈 `.env.example`만 둡니다. 과거 커밋 이력에 남은 키는 반드시 재발급해서 씁니다.

---

## 🎯 목표

<aside>

AI 기반 도서 분석과 맞춤형 추천 시스템을 제공하는 웹사이트를 구축하여, 독자에게 최적의 도서를 추천하고 도서에 대한 정보를 공유할 수 있는 커뮤니티 기능을 제공한다.

</aside>

## 👥 서비스 대상

<aside>

1. 독자
    - 다양한 도서에 대한 분석과 리뷰를 통해 자신에게 맞는 도서를 찾을 수 있다.
    - 다른 독자들과 정보를 공유하고 최적의 도서를 추천 받을 수 있다.
</aside>

## 🧩 제공 기능

<aside>

1. AI 기반 도서 분석 및 추천
    - 다양한 장르와 형태의 도서를 분석하여 사용자에게 맞춤형 도서를 추천한다.
    - 가장 구현이 단순한 AI 활용을 목표로 함 + 구체적 방식 논의 필요
2. 사용자 리뷰 및 감상평 공유
    - 독자가 읽은 도서에 대한 리뷰와 감상평을 작성하고 공유할 수 있다.
    - 사용자들 간의 활발한 소통을 위한 커뮤니티 기능(댓글, 좋아요, 팔로우 등)을 제공한다.
3. 관심 도서 목록 관리
    - 사용자가 관심 있는 도서를 목록으로 관리하고 쉽게 접근할 수 있도록 도와준다.
</aside>

## ⭐ 필수 기능

<aside>

1. 도서 데이터 관리 시스템
    - 다양한 도서 정보를 수집하고 관리하는 데이터베이스 구축
    - 도서의 기본 정보(제목, 저자, 출판사, 장르 등) 외에도 리뷰와 감상평 등의 메타데이터 관리
2. AI 기반 추천 알고리즘
    - 사용자의 취향에 맞춘 도서를 추천하는 알고리즘 구현
    - 머신러닝 모델을 활용하여 사용자 맞춤형 도서 추천
3. 사용자 인터페이스(UI)
    - 직관적이고 사용자 친화적인 UI 설계
    - 도서 목록, 리뷰 작성 및 공유, 관심 도서 관리 등을 간편하게 이용할 수 있는 인터페이스
4. 리뷰 및 커뮤니티 기능
    - 사용자가 도서 리뷰와 감상평을 작성하고, 다른 사용자와 소통할 수 있는 기능
    - 댓글, 좋아요, 팔로우 등의 상호작용 기능을 통한 사용자 참여 유도
5. 보안 및 권한 관리
    - 사용자 정보 보호를 위한 보안 강화
    - 사용자 별 권한 관리 (일반 사용자, 관리자 등)
</aside>

## 🛠 프로젝트 원칙

### 🔀 branch 생성 원칙

<aside>

branch를 생성할 때, 다음 원칙을 따른다.

```bash
git switch -c figure/<기능명>
```

branch는 다음과 같이 정의한다.

1. master
    - 항상 안정적으로 작동하는 최종 배포 버전을 유지하는 branch이다.
    - 해당 branch에는 직접 push하지 않으며, 반드시 PR을 통해 충분한 코드 리뷰와 테스트 후 병합된다.
2. develop
    - 개발 중인 버전의 기본 구조를 담당한다.
    - 각 feature branch에서 개발된 기능을 이 branch로 통합하며, 통합 전에 기능 테스트가 완료되어야 한다.
3. figure/기능
    - 특정 기능을 구현하기 위해 생성하는 branch이다.
    - branch명은 `figure/login`, `figure/book-search`처럼 작업 목적이 명확히 드러나도록 작성한다.
    - 기능 개발이 완료되면 develop branch로 merge하며, master로 직접 merge하지 않는다.
4. hotfix
    - master branch에서 치명적인 오류가 발생했을 때 즉시 수정하기 위한 branch이다.
    - 수정 사항은 master에 반영한 후, 동일 내용이 develop에도 반영되도록 병합한다.
</aside>

### 📝 Issue 생성 원칙

<aside>

issue를 생성할 때, 다음 원칙을 따른다.

```markdown
[말머리] 제목

## Todo
- [x] ...
- [ ] ...
```

말머리는 다음과 같이 정의한다.

| 말머리 | 설명 |
| --- | --- |
| ADD | 새로운 기능/코드/파일 추가 |
| FIX | 버그 수정 또는 잘못된 로직 수정 |
| RENAME | 파일 이름 또는 함수/변수 이름 변경 |
| DELETE | 코드 또는 파일 삭제 |
| REFACTOR | 기능 변경 없이 코드 구조 개선 |
| MOVE | 파일/디렉토리 이동 |
| DOCS | 문서/주석/README 등 수정 |

예시는 다음과 같다.

```markdown
[DOCS] README.md 작성

## Todo
- [ ] README.md 작성하기
```

</aside>

### 🧾 Commit 기록 원칙

<aside>

commit을 할 때, 다음 원칙을 따른다.

```bash
git commit -m '[말머리] <commit 제목>'
```

말머리는 다음과 같이 정의한다.

| 말머리 | 설명 |
| --- | --- |
| ADD | 기능 혹은 코드가 추가 되었을 경우 작성 |
| FIX | 기존에 작성된 코드에 버그 및 수정된 기능이 있을 경우 사용 |
| RENAME | 파일 이름 및 명시된 이름이 변경 되었을 경우 사용 |
| REMOVE | 코드가 삭제 된 경우 사용 |
| DELETE | 파일이 삭제된 경우 사용 |
| REFACTOR | 코드를 전면 수정할 경우 사용 |
| MOVE | 파일이 다른 디렉토리로 이동된 경우 사용 |

예시는 다음과 같다.

```bash
git commit -m '[RENAME] inde.html -> index.html'
```

</aside>

### 🔍 PR 작성 원칙

<aside>

PR를 생성할 때, 다음 원칙을 따른다.

```markdown
[말머리] 제목

## Summary
- ...
- ...

## Description

## Issue Tags
- Closed: #16
```

말머리는 다음과 같이 정의한다.

| 말머리 | 설명 |
| --- | --- |
| ADD | 새로운 기능/코드/파일 추가 |
| FIX | 버그 수정 또는 잘못된 로직 수정 |
| RENAME | 파일 이름 또는 함수/변수 이름 변경 |
| DELETE | 코드 또는 파일 삭제 |
| REFACTOR | 기능 변경 없이 코드 구조 개선 |
| MOVE | 파일/디렉토리 이동 |
| DOCS | 문서/주석/README 등 수정 |

예시는 다음과 같다.

```markdown
[RENAME] inde.html -> index.html

## Summary
- 파일명을 수정했습니다.

## Description
1. 파일명 수정
파일명에 오류가 있어서 inde.html을 index.html로 수정했습니다.

## Issue Tags
- Closed: #1
```

</aside>
