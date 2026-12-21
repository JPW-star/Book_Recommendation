# 리팩토링 보고서 (figure/refactor)

`develop`(기준 커밋 `5cf5d7d`)에서 갈라진 `figure/refactor` 브랜치의 변경 요약입니다. PR 본문의 바탕으로 쓰도록 정리했습니다. 세부 계약은 [`REFACTOR_SPEC.md`](REFACTOR_SPEC.md)에 있습니다.

- 작업일: 2026-12-21
- 커밋: 18개 (`87535f9` ~ 이 보고서 갱신 커밋)
- 규모(`git diff --shortstat origin/develop...HEAD`): 582개 파일, +55,211 / -21,860줄

## 1. 왜 다시 만들었나

팀 프로젝트로 완성한 `develop`을 실제로 띄워 분석해 보니, 기능은 화면에 보이지만 보안·데이터 정합성·성능 문제가 구조 깊숙이 있었습니다. 부분 수정보다 계약(명세)을 먼저 정하고 앱 단위로 다시 쓰는 편이 빠르다고 판단했습니다.

분석에서 확인한 주요 문제:

| 문제 | 원인 |
|---|---|
| 회원정보 수정 시 비밀번호가 평문으로 저장됨 | `ModelSerializer`의 기본 `update()`가 `password`를 그대로 저장 (`set_password` 미사용) |
| 스레드 수정(PUT)이 500 | 수정 뷰가 serializer에 `request` context를 넘기지 않아 `is_liked` 계산에서 예외 |
| 공개 프로필이 이메일과 알림 목록을 노출 | 내 정보와 공개 프로필이 같은 `UserSerializer`(email, notifications 포함)를 사용 |
| Windows에서 요청이 500으로 실패 | 뷰의 이모지 `print()`가 cp949 콘솔에서 `UnicodeEncodeError` |
| `/books/` 한 번에 약 10초, 쿼리 9천여 개, 응답 7.4MB | 페이지네이션 없이 1만 권 전체 반환 + 행마다 좋아요 수·여부 쿼리(N+1) |
| 스레드 좋아요가 엉뚱한 도서에 눌림 | 프론트가 `/books/{thread.id}/likes/`로 요청 |
| 구글 로그인으로 기존 계정 탈취 가능 | allauth가 이메일 인증 없이(`ACCOUNT_EMAIL_VERIFICATION = "none"`) 같은 이메일 계정에 소셜 로그인을 연결. 남의 이메일로 먼저 가입해 두는 pre-account hijacking에 취약 |
| 평판 점수 무한 획득 | `post_save` 시그널로 작성 때마다 지급하고 삭제 시 회수하지 않음. 글을 썼다 지우기를 반복하면 점수가 계속 오름. 픽스처 로드 때도 시그널이 돌아 점수가 쌓임. 시그널 실행 순서에 따라 출석 배지가 누락되는 문제도 있었음 |
| 출석이 UTC 기준 | 한국 시간 오전 9시 전후로 하루가 갈림 |
| AI 추천이 유료 호출 후 빈 결과 | 벡터 DB가 비어 있어도 질의 확장·임베딩·LLM을 모두 호출한 뒤 200 `[]`. 키가 없거나 예외가 나면 예외 문자열이 담긴 500 |
| 카테고리 오분류 | '시' 부분 문자열 매칭으로 '시험' 책이 시/에세이로 가고, 만화 대부분과 시집·비소설 상당수가 '소설'에 들어가 있었음. 만화를 가리려고 `\d+권$` 패턴만 쓰면 소설·수험서 세트(`전4권`)까지 만화가 됨 |
| 비밀값이 저장소에 커밋됨 | `Back/.env_sample.txt`에 실제 구글 OAuth client secret, 이력에 알라딘 TTB 키와 Django `SECRET_KEY`, 추적 중인 `Front/ssafy-book/.env` |
| 토큰이 localStorage에 저장됨 | DRF Token을 Pinia persist로 보관해 XSS 한 번에 영구 토큰 유출 |
| 자동화된 테스트 없음 | 실행 중인 서버에 `requests`로 요청하는 스크립트(`TESTs/`)만 존재 |

이 문제들을 바탕으로 정한 결정(명세 §0)은 다음과 같습니다.

- 인증은 simplejwt. access는 응답 본문으로 받아 메모리에만, refresh는 httpOnly 쿠키로 두고 회전·블랙리스트 처리. dj-rest-auth와 allauth는 제거
- 구글 로그인은 GIS ID 토큰을 서버에서 검증하고 `sub`로 식별. client secret은 쓰지 않음
- 모든 앱의 마이그레이션을 `0001_initial`부터 새로 생성
- 기존 garden(초록·웜톤) 디자인은 유지하고 디자인 토큰으로 정리
- 도서 좋아요는 폐지하고 서재(WISH)로 통합. 스레드 좋아요는 유지
- 신규 기능: 서재와 별점, 알림 센터, AI 고도화, 관리자 모더레이션

## 2. 영역별 변경

### 공통 구조와 도구

- `book_system` → `config`. 설정을 `base`/`dev`/`test`/`prod`로 나누고 prod는 필수 환경 변수가 없으면 기동하지 않습니다. `wsgi`/`asgi` 기본값은 prod입니다.
- `core` 앱 신설: 페이지네이션, `{code, message, details}` 에러 형식, 권한, 쓰로틀, id 범위 검증 필드, 테스트 팩토리
- 앱 재편: `badges` → `gamification`, 알림은 `notifications`, 신고는 `moderation`으로 분리
- 모든 앱이 `views → services/selectors → models` 계층을 따르고, 시그널을 없애고 서비스 함수를 명시적으로 호출합니다.
- `print` 금지, `logging`만 사용. ruff(lint + format, 줄 길이 100), pytest + factory-boy, `requirements.in`/`requirements.txt`/`requirements-dev.txt` 분리
- 프론트: ESLint(flat) + Prettier + Vitest 도입, vite·axios 보안 업데이트, `vue-jwt-decode`와 `pinia-plugin-persistedstate` 제거
- GitHub Actions CI: 백엔드(ruff check, ruff format --check, makemigrations --check, pytest), 프론트(lint, vitest, build)
- 정리: `ETC/`, `TESTs/`, `create_test_users.py`, `Back/package*.json`, 알라딘 API 매뉴얼 PDF, 비밀값이 든 예시 파일 삭제. `.gitignore`를 루트 하나로 통합하고 값이 빈 `.env.example`만 둡니다.

### 인증·계정 (`accounts`)

- DRF Token + dj-rest-auth → simplejwt. access 15분(메모리), refresh 7일(`refresh_token` httpOnly 쿠키, SameSite=Lax, Path=`/api/v1/auth/`, prod에서 Secure)
- refresh는 매번 회전하고 이전 토큰을 블랙리스트에 넣습니다. 여러 탭이 동시에 갱신해도 30초 유예 시간 동안 같은 새 토큰 쌍을 주고, 프론트는 Web Locks로 탭 사이 갱신을 직렬화합니다.
- 구글 로그인: ID 토큰 서버 검증, `email_verified` 필수, 연결되지 않은 같은 이메일 로컬 계정이 있으면 409 `email_conflict`(자동 연결 금지). client id는 백엔드 `GOOGLE_CLIENT_ID` 하나로 관리하고 프론트는 `GET /api/v1/auth/config/`로 받습니다.
- 비밀번호 변경 시 그 사용자의 모든 refresh 토큰 무효화. 구글 전용 계정의 첫 비밀번호 설정과 탈퇴 흐름
- username·email 대소문자 무시 유일, 라우트 예약어 금지, 로그인 대소문자 무시
- 쓰로틀: 로그인 IP별 10/min에 더해 아이디별 실패 10/hour(`login_failure`), 가입 5/hour. 클라이언트 IP는 `DJANGO_NUM_PROXIES`만큼만 `X-Forwarded-For`를 신뢰
- 공개 프로필(`UserPublic`)과 내 정보(`Me`) 직렬화를 분리해 이메일·알림 노출 제거. 비활성 계정은 프로필·목록·카운트에서 모두 제외
- 출석은 KST 기준 하루 1회, 로그인·구글 로그인·가입·`GET /users/me/`에서 기록

### 도서·서재 (`books`)

- 목록은 페이지네이션(기본 20, 최대 100)과 고정 쿼리 수(1~4개). 실데이터 1만 권 기준 첫 페이지 30ms 이하
- 검색은 공백으로 나눈 단어(최대 5개)를 모두 포함하는 책. 카테고리 필터, 정렬 5종(인기, 별점, 출간일, 제목, 알라딘 평점)
- 자동완성(제목·저자 접두 우선, 쿼리 1개), 인기 10권, 메인 추천 3권(부족하면 인기 도서로 채움)
- 상세에 별점 평균(사사오입)·분포, 내 서재 상태, 숨김을 뺀 스레드 수
- 서재 `ShelfEntry`: WISH/READING/READ, 별점 1~5, 시작·완료일. PUT upsert, 상태별 날짜 규칙, KST 기준 미래 날짜 금지
- `ShelfEntry(book, rating)` 인덱스로 서재 6만 건 기준 인기순 첫 페이지 약 40ms
- 데이터 커맨드: `import_books`(정제, 카테고리 재분류: 만화 +626권, 수험서 +209권, 굿즈 제외, 고해상도 표지, isbn13 upsert), `recategorize_books [--apply]`(기존 DB에 분류 규칙 재적용, 알라딘 경로 없이 '소설'로 분류된 시집·비소설 재판단), `seed_demo`(dev 전용), `fetch_aladin`(키를 출력에서 가림)

### 커뮤니티·모더레이션 (`threads`, `moderation`)

- 스레드 수정은 PATCH(도서 변경 불가, PUT은 405). 작성자만 수정, 작성자·staff 삭제. 댓글은 스레드 작성자도 삭제 가능
- 좋아요는 `/threads/{id}/like/` POST·DELETE로 멱등
- 피드: 도서·사용자·팔로잉·검색·정렬, 인기 스레드(최근 30일 좋아요 순, 부족하면 전체 기간)
- 신고(자기 글 400, 중복 409, 숨김·없는 대상 404)와 관리자 처리(숨기면 같은 대상 신고 일괄 처리 + 작성자 알림, 기각, 숨김 해제). 숨김 콘텐츠는 일반 사용자에게 목록에서 빠지고 상세는 404

### 평판·알림 (`gamification`, `notifications`)

- `ReputationEvent` 원장, `(user, kind, object_id)` 유니크. 삭제·좋아요 취소 시 회수, 스레드 삭제 시 받은 좋아요와 달린 댓글 점수까지 회수. 본인 좋아요 제외
- 랭크 R1~R5(0/50/200/500/1000점, 내려가지 않음), 기본 배지 7종(데이터 마이그레이션), 레벨업·배지 획득 시 알림
- `notify()` 한 곳에서 알림 생성. 자기 행동 제외, 읽지 않은 같은 팔로우·좋아요 알림 중복 방지, 문장은 서버가 생성

### AI 추천 (`recommendations`)

- `clients`(OpenAI·임베딩 싱글턴, 타임아웃·재시도 제한) / `retrieval`(Chroma, 동기화, 후보 정리) / `prompts` / `services`로 분리
- 유료 호출 전에 키, 컬렉션, 임베딩 모델 일치 확인. 질의 확장은 추가 요청이 있을 때만(캐시, 짧은 타임아웃)
- 같은 카테고리 가중 검색과 범위 확장, 서재·작성·👎 도서와 판본 중복 제외, pydantic 구조화 출력으로 후보 id만 허용
- 모든 AI 실패는 200 폴백(같은 카테고리 인기 도서). 응답에 `source`와 `fallback_reason`(`not_configured`/`unavailable`/`no_candidates`/`partial`)을 담고 예외 문자열은 내보내지 않음
- 사용자 입력과 도서 텍스트는 이스케이프한 데이터 블록으로만 프롬프트에 넣어 인젝션 방지
- 추천 기록과 피드백(upsert), For You(서재·별점·스레드·피드백 기반 취향 벡터, LLM 미사용), 비슷한 책(저장된 임베딩만 사용), staff용 헬스 체크
- 커맨드: `embed_books`(증분·재구축·정리·dry-run), `vector_health`. 컬렉션 이름이 `books_v1` → `books_v2`로 바뀜

### 프론트엔드

- `api/http.js` 단일 axios 인스턴스: Bearer 부착, 401이면 single-flight refresh 후 재시도, `ApiError`로 에러 정규화
- 스토어 재작성: `auth`(토큰 메모리 보관, 쿠키로 세션 복원, 탭 간 로그아웃 동기화), `notifications`(60초 폴링), `books`(카테고리 캐시), `ui`(토스트·확인창). localStorage 사용 제거
- 라우터: 전 화면 lazy loading, `requiresAuth`/`guestOnly`/`staffOnly` 가드, 404, 안전한 redirect
- 디자인 토큰(`tokens.css`)과 공용 컴포넌트, 반응형 헤더·모바일 내비, 접근성(포커스 링, 페이지 전환 시 `<main>` 포커스, reduced motion)
- 모든 화면 재구현: 홈, 도서 탐색(검색·카테고리·정렬을 URL 쿼리 하나로 통합, 무한 스크롤), 도서 상세, 서재 컨트롤(낙관적 업데이트), 스레드 피드·상세·작성, 프로필(기록·서재·배지·통계 탭, 히트맵), 랭킹, 알림 센터와 축하 모달, AI 추천(진행 단계·취소·폴백 안내·피드백·기록·For You), 설정, 관리자 신고 처리
- `alert`/`confirm`/`v-html` 금지(ESLint), `VITE_GOOGLE_CLIENT_ID` 제거

## 3. 새 기능

- 서재(읽고 싶은 / 읽는 중 / 다 읽음)와 별점, 도서별 별점 분포
- 알림 센터(팔로우·좋아요·댓글·레벨업·배지·숨김), 헤더 알림 벨, 레벨업·배지 축하 모달
- 신고와 관리자 모더레이션 화면
- 프로필 통계(활동 히트맵, 월별 완독, 장르 분포)와 배지 탭, 팔로워·팔로잉 목록
- AI 추천 기록·피드백, For You, 비슷한 책, 관심 장르(콜드 스타트)
- 도서 자동완성, 팔로잉 피드 탭, 인기 스레드

## 4. 호환되지 않는 변경

- DB 초기화 필요: 모든 마이그레이션을 새로 만들었으므로 기존 `db.sqlite3`는 쓸 수 없습니다. 지우고 `migrate` → `import_books fixtures/master_data.json` → (dev) `seed_demo` 순서로 다시 만듭니다. 기존 사용자 데이터는 옮기지 않았습니다.
- 벡터 DB 재생성 필요: 컬렉션이 `books_v2`로 바뀌었으므로 `embed_books`를 실행해야 AI 추천이 폴백 없이 동작합니다.
- API 경로: 모두 `/api/v1/` 아래로 정리했습니다. `/dj-rest-auth/*`와 `/api/v1/accounts/*`는 없어지고 `/api/v1/auth/*`, `/api/v1/users/*`로 바뀌었습니다. 도서 좋아요(`/books/{id}/likes/`)는 서재(`PUT /books/{id}/shelf/`)로 대체했고, 스레드 좋아요는 `/threads/{id}/like/`입니다. 부분 수정은 PATCH만 받습니다.
- 응답 형태: 목록은 `{count, next, previous, results}`로 페이지네이션되고 에러는 `{code, message, details}`입니다. AI 추천 응답은 배열에서 `{id, source, fallback_reason, items}` 객체로 바뀌었습니다.
- 인증 방식: `Authorization: Token ...` → `Authorization: Bearer <access>` + refresh 쿠키. 기존 토큰은 무효이고 사용자는 다시 로그인해야 합니다. refresh 쿠키가 SameSite=Lax이므로 프론트와 API는 같은 사이트에 배포해야 합니다.
- 설정: `book_system.settings` → `config.settings.{dev,test,prod}`. 환경 변수 이름은 `Back/.env.example`을 따릅니다. 프론트의 `VITE_GOOGLE_CLIENT_ID`는 쓰지 않습니다.
- 런타임: Python 3.12 이상, Node 22.13 이상

## 5. 테스트

| 구분 | 결과 | 명령 |
|---|---|---|
| 백엔드 | 942개 통과 | `cd Back && pytest -q` |
| 프론트엔드 | 51개 파일, 394개 통과 | `cd Front/ssafy-book && npx vitest run` |

2026-12-21 최종 커밋 기준이며, CI와 같은 순서(ruff check/format, makemigrations --check, pytest / npm ci, lint, test, build)로 모두 통과했습니다. 이전 `develop`의 테스트는 18개였고 그중 5개(실패 3, 오류 2)가 깨져 있었습니다.

브라우저 E2E는 두 번 돌렸습니다. 첫 회에서 차단 수준 결함은 없었고 Minor 9건·Cosmetic 7건이 나왔으며, 수정 후 재검증에서 모두 해결된 것을 확인했습니다(회원가입·세션 유지, 서재, 스레드·댓글·좋아요, 신고와 관리자 숨김/해제, 알림, AI 폴백, 390px 모바일).

명세 §7이 요구한 회귀 테스트(비밀번호 평문 저장, 스레드 수정 500, 프로필 이메일 노출, 평판 무한 획득, 출석 UTC 기준, 픽스처 로드 시 시그널 작동)를 포함하고, 목록 API는 쿼리 수가 데이터 양과 무관한지 `django_assert_max_num_queries`로 검사합니다. AI 테스트는 가짜 LLM·임베딩과 임시 Chroma 컬렉션으로 네트워크 없이 돕니다.

## 6. 남은 일 (메인테이너)

1. 비밀값 재발급: git 이력에 남은 구글 OAuth client secret, 알라딘 TTB 키, Django `SECRET_KEY`는 노출된 것으로 보고 폐기·재발급해야 합니다. 파일을 지워도 이력에는 남습니다. 이번 구조에서는 구글 client secret 자체가 필요 없으므로 기존 secret은 폐기만 하면 됩니다. 필요하면 이력 정리(`git filter-repo` 등)도 검토하되, 재발급이 먼저입니다.
2. `Back/.env`에 `GOOGLE_CLIENT_ID`를 설정하고, Google Cloud Console의 승인된 JavaScript 원본에 프론트 주소(개발은 `http://localhost:5173`)를 등록합니다.
3. `OPENAI_API_KEY`(필요하면 `OPENAI_BASE_URL`)를 설정하고, 서버를 멈춘 상태에서 `embed_books --dry-run` → `embed_books` → `vector_health --strict`로 벡터를 만듭니다.
4. 기존 로컬 DB를 지우고 다시 만듭니다(4절).
5. 배포한다면 `config.settings.prod` 필수 변수, `DJANGO_NUM_PROXIES`, 같은 사이트 배포, 공유 캐시 설정을 확인합니다(루트 README의 "배포 시 주의").
6. `figure/refactor` → `develop` → `master` 병합 전에 CI 통과와 실제 화면 점검을 한 번 더 합니다.
