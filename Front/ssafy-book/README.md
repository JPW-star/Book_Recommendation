# 프론트엔드 가이드

Vue 3(`<script setup>`) + Vite 7 + vue-router 4 + Pinia 3 + axios로 만든 SPA입니다. 설계 기준은 [`docs/REFACTOR_SPEC.md`](../../docs/REFACTOR_SPEC.md) §6이고, 백엔드 API는 같은 문서의 §4에 있습니다.

## 시작하기

Node `^22.13.0`, `^24`, `>=26` 중 하나가 필요합니다(CI는 22).

```bash
npm ci
npm run dev        # http://localhost:5173, /api는 http://127.0.0.1:8000으로 프록시
```

백엔드(`Back/`에서 `python manage.py runserver`)가 함께 떠 있어야 합니다. 브라우저는 `localhost:5173`으로 접속해야 refresh 쿠키가 같은 오리진으로 오가서 새로고침 후에도 로그인이 유지됩니다.

### 환경 변수

`.env.example`을 `.env.local`로 복사해서 씁니다. 개발 중에는 아무것도 채우지 않아도 됩니다.

| 변수 | 설명 |
|---|---|
| `VITE_API_BASE_URL` | API 서버 주소. 비우면 같은 오리진의 `/api/v1`로 요청하고 dev에서는 Vite 프록시가 Django로 넘깁니다. 다른 주소를 쓴다면 화면과 같은 사이트여야 쿠키가 전달됩니다. |

구글 로그인 client id는 프론트 환경 변수로 받지 않습니다. `useGoogleSignIn`이 `GET /api/v1/auth/config/`의 `google_client_id`를 페이지당 한 번 받아 오고, 값이 null이거나 요청이 실패하면 구글 버튼을 그리지 않습니다. 예전의 `VITE_GOOGLE_CLIENT_ID`는 지워도 됩니다. 설정은 백엔드 `GOOGLE_CLIENT_ID` 하나뿐입니다.

## 스크립트

| 명령 | 설명 |
|---|---|
| `npm run dev` | 개발 서버 (Vue DevTools 플러그인 포함) |
| `npm run build` / `npm run preview` | 프로덕션 빌드(`dist/`) / 빌드 결과 미리 보기 |
| `npm run lint` / `npm run lint:fix` | ESLint (flat config, eslint-plugin-vue, prettier 호환) |
| `npm run format` / `npm run format:check` | Prettier (2칸, 작은따옴표, 세미콜론 없음, 100자, trailing comma) |
| `npm run test` / `npm run test:watch` | Vitest 1회 실행 / 감시 모드 |

## 폴더 구조

```
src/
  main.js, App.vue     앱 생성, 스타일 로드, 세션 만료 처리, 헤더·<main>·토스트·확인창 배치
  api/                 http.js(axios 인스턴스) + auth, users, books, shelf, threads, comments,
                       notifications, moderation, recommendations
  stores/              auth, notifications, books, ui
  composables/         재사용 로직 (아래 표)
  router/index.js      라우트, 가드, scrollBehavior
  components/
    common/            BaseButton, BaseModal, ConfirmDialog, ToastHost, Spinner, Skeleton, EmptyState,
                       FormField, Chip, TabNav, PageHeader, Pagination, StarRating, UserAvatar, BookCover, AppIcon
    layout/            AppHeader, AppFooter, PageShell, AppLogo, HeaderSearch, NotificationBell, UserMenu, MobileNav
    home/ book/ books/ shelf/ thread/ comment/ profile/ ranking/ settings/
    ai/ auth/ moderation/ notification/
                       화면별 컴포넌트와 그 화면 전용 로직(useXxx.js, 순수 함수 모듈)
  views/               라우트 화면: home, books, threads, profile, auth, settings, ai, notifications, admin, errors
  assets/styles/       tokens.css(디자인 토큰), base.css(리셋·타이포·포커스), utilities.css
  assets/images/       배지 이미지
  utils/               format.js, constants.js, redirect.js(safeRedirect), dom.js(포커스·스크롤 잠금·레이어 스택)
  test/mockAdapter.js  테스트용 axios 어댑터
```

공용 컴포넌트는 파일 상단 주석에 props, slots, emits를 적어 두었습니다.

## API 계층

- 모든 요청은 `api/http.js`의 axios 인스턴스를 거칩니다. baseURL은 `${VITE_API_BASE_URL}/api/v1`, `withCredentials: true`, 타임아웃 15초입니다.
- 도메인 모듈은 `api.get/post/put/patch/delete`(응답의 `data`만 돌려주는 래퍼)를 써서 함수 하나에 엔드포인트 하나를 둡니다. 화면은 axios를 직접 부르지 않습니다.
- 요청 인터셉터가 메모리의 access 토큰을 `Authorization: Bearer`로 붙입니다. 로그인·가입·갱신 같은 요청은 `skipAuthHeader`, `skipAuthRefresh` 옵션으로 이 처리를 건너뜁니다.
- 응답이 401이면 `refreshAccessToken()`으로 refresh를 한 번만 시도하고 원래 요청을 다시 보냅니다. 동시에 여러 요청이 401을 받아도 refresh 요청은 하나만 나갑니다(single-flight). 탭 사이에서는 Web Locks(`navigator.locks`)로 갱신을 직렬화합니다.
- refresh가 401/403이면 세션이 끝난 것으로 보고 auth 스토어의 세션 만료 처리를 부릅니다. 로그인이 필요한 화면이면 `/signin?redirect=...`로 보내고 토스트로 알립니다. 429, 5xx, 네트워크 오류는 일시적인 실패로 보고 세션을 유지합니다.
- 실패는 모두 `ApiError {status, code, message, details}`로 정규화됩니다. `message`는 그대로 사용자에게 보여 줄 수 있는 한국어이고, 폼 필드 에러는 `getFieldErrors(err)`로 `{field: msg}`를 얻어 `FormField`의 `error`에 넣습니다. 요청을 취소한 경우 `err.isCanceled`가 true이고 알리지 않습니다.
- http 모듈은 스토어를 import하지 않습니다. auth 스토어가 `configureHttpAuth()`로 토큰 getter/setter와 만료 콜백을 넘깁니다(순환 import 방지).

## 스토어

| 스토어 | 내용 |
|---|---|
| `auth` | access 토큰(메모리), `me`, `ready`. `bootstrap()`은 앱 시작 시 refresh 쿠키로 세션을 복원하고 실패해도 reject하지 않습니다. `login`, `register`, `googleLogin`, `logout`, `refreshMe`. 로그아웃은 BroadcastChannel로 다른 탭에도 알립니다. |
| `notifications` | 읽지 않은 알림 수와 60초 폴링(`start`/`stop`은 App.vue가 로그인 상태에 따라 호출). 늦게 온 응답이 새 값을 덮지 않도록 요청 번호로 걸러 냅니다. 목록은 화면이 `usePaginatedList`로 불러옵니다. |
| `books` | 카테고리 목록 캐시. 동시에 여러 번 불려도 요청은 하나입니다. |
| `ui` | 토스트 큐와 확인 대화상자 상태. 직접 쓰지 말고 `useToast`/`useConfirm`을 씁니다. |

Pinia persist는 쓰지 않으며 토큰과 개인정보를 localStorage에 저장하지 않습니다. 스토어는 alert와 router를 쓰지 않고, 화면 이동과 토스트는 호출한 화면이 합니다.

## Composables

| 이름 | 용도 |
|---|---|
| `useAsync` | 비동기 함수 하나의 loading/error/data. 겹쳐 호출되면 마지막 결과만 반영 |
| `usePaginatedList` | DRF 페이지네이션 목록. `mode: 'append'`(무한 스크롤) 또는 `'replace'`(페이지 버튼). params가 바뀌면 이전 요청을 취소하고 1페이지부터 다시 |
| `useInfiniteScroll` | sentinel 요소가 보이면 다음 페이지 로드(IntersectionObserver) |
| `useToast` | `toast.success/error/info`. `alert` 대신 |
| `useConfirm` | `await confirm({...})`로 확인 대화상자. `window.confirm` 대신 |
| `useClickOutside` | 드롭다운·팝오버 바깥 클릭 감지 |
| `useGoogleSignIn` | `/auth/config/`에서 client id를 받고 GIS 스크립트를 처음 필요할 때 한 번만 로드해 버튼을 그림 |
| `useRequireAuth` | 로그인이 필요한 동작 앞에서 `requireAuth()`. 비로그인이면 안내 후 로그인 화면으로 |
| `useUnsavedChangesGuard` | 작성 중 이탈 확인(라우트 이동은 확인창, 새로고침·닫기는 beforeunload) |
| `useDocumentTitle` | 도서명·사용자명처럼 데이터에 따라 바뀌는 문서 제목 |

화면 하나에서만 쓰는 로직은 해당 컴포넌트 폴더에 둡니다. 예: `components/ai/useRecommendation.js`, `components/shelf/useShelfEntry.js`, `components/thread/useThreadLike.js`, `components/profile/useFollowToggle.js`.

## 라우팅

모든 화면은 lazy import로 나뉘어 있습니다. 링크는 경로 문자열 대신 이름으로 만듭니다(`{ name: 'bookDetail', params: { id } }`).

| 이름 | 경로 | meta |
|---|---|---|
| `home` | `/` | |
| `books` | `/books` (`?q`, `category`, `ordering`) | |
| `bookDetail` | `/books/:id` | |
| `threadCreate` | `/books/:id/threads/new` | requiresAuth |
| `threads` | `/threads` | |
| `threadDetail` | `/threads/:id` | |
| `threadEdit` | `/threads/:id/edit` | requiresAuth |
| `profile` | `/users/:username` | |
| `ranking` | `/ranking` | |
| `ai` | `/ai` | requiresAuth |
| `notifications` | `/notifications` | requiresAuth |
| `settings` | `/settings` | requiresAuth |
| `signin`, `signup` | `/signin`, `/signup` | guestOnly |
| `adminReports` | `/admin/reports` | requiresAuth, staffOnly |
| `notFound` | 그 밖의 경로 | |

- 전역 가드는 `auth.bootstrap()`이 끝나길 기다린 뒤 판단합니다. `requiresAuth`는 `/signin?redirect=<원래 경로>`로, `guestOnly`는 `safeRedirect(redirect)` 또는 홈으로 보냅니다. `staffOnly`는 staff가 아니면 같은 URL에서 404 화면을 보여 줍니다.
- `:id`는 숫자만 매칭하고 props로 Number를 넘깁니다. `ThreadFormView`는 `{bookId, threadId, mode}`, `ProfileView`는 `{username}`을 받습니다.
- 문서 제목은 `meta.title`로 정하고, 데이터에 따라 바뀌면 화면에서 `useDocumentTitle`을 씁니다.
- 같은 경로에서 쿼리만 바뀌면(필터, 탭) 스크롤을 유지하고, 다른 페이지로 가면 맨 위로, 뒤로 가기는 이전 위치로 돌아갑니다. 경로가 바뀌면 `<main>`으로 포커스를 옮겨 스크린리더가 페이지 전환을 알 수 있게 합니다.
- 로그인 후 돌아갈 경로는 항상 `safeRedirect(route.query.redirect)`로 검사합니다(외부 URL로 나가는 것을 막음).

## 디자인 토큰

`src/assets/styles/tokens.css`에 있고, 컴포넌트 CSS에서는 hex 색을 직접 쓰지 않고 변수만 씁니다. 전체 목록은 명세 §6.4에 있습니다.

| 분류 | 토큰 |
|---|---|
| 팔레트 | `--garden-50`~`--garden-900`(초록), `--warm-50`~`--warm-500`(웜톤) |
| 의미 색 | `--text-strong`, `--text`, `--text-muted`, `--text-inverse`, `--surface`, `--surface-muted`, `--border`, `--border-strong`, `--danger`, `--danger-soft`, `--danger-strong`, `--success`, `--success-soft`, `--info`, `--info-soft`, `--gold`, `--gold-soft`, `--warning-text`, `--overlay`, `--header-bg` |
| 랭크·아바타 | `--rank-r1`~`--rank-r5`, `--avatar-1`~`--avatar-8` |
| 글꼴·크기 | `--font-sans`(Pretendard), `--font-serif`(Noto Serif KR), `--fs-12`~`--fs-40` |
| 간격·모서리·그림자 | `--sp-1`(4px)~`--sp-16`(64px), `--radius-sm`~`--radius-xl`, `--radius-pill`, `--shadow-xs`~`--shadow-lg`, `--focus-ring` |
| 레이아웃·모션 | `--header-h`(72px), `--container`(1200px), `--ease`, `--dur-fast`, `--dur`, `--z-header`, `--z-dropdown`, `--z-modal`, `--z-toast` |

- 브레이크포인트는 480, 768, 1024, 1200px입니다. 미디어쿼리에서는 CSS 변수를 쓸 수 없으므로 숫자를 그대로 씁니다(`@media (max-width: 768px)`).
- 텍스트 색으로 `--garden-400`보다 연한 색은 쓰지 않습니다(WCAG AA 대비).
- `:focus-visible`에는 `box-shadow: var(--focus-ring)`을 씁니다. `prefers-reduced-motion`이면 애니메이션을 끕니다.

## 작성 규칙

- 컴포넌트는 `<script setup>`만 쓰고 블록 순서는 script, template, style입니다(ESLint로 강제).
- `alert`, `confirm`은 쓰지 않습니다(`no-alert` 규칙). `useToast`, `useConfirm`을 씁니다. `v-html`도 금지입니다.
- 헤더 높이만큼의 오프셋은 App.vue의 `<main>`이 처리합니다. `PageShell`은 컨테이너 폭과 위아래 여백만 맡습니다.
- 목록은 `usePaginatedList(fetcher, { params, mode })`, 무한 스크롤은 `useInfiniteScroll(sentinelRef, list.loadMore, { enabled })`로 만듭니다.
- 로그인이 필요한 버튼 동작은 `useRequireAuth().requireAuth()`로 시작합니다.
- 좋아요, 팔로우, 서재처럼 즉시 반영되어야 하는 동작은 낙관적으로 업데이트하고 실패하면 마지막 확정값으로 되돌립니다.
- 상수(서재 상태, 랭크, 신고 사유, 알림 타입, 정렬, 글자 수 제한 등)는 `utils/constants.js`에 모으고, 날짜·숫자·별점 표시는 `utils/format.js`를 씁니다.

## 테스트

Vitest + @vue/test-utils + jsdom을 씁니다. 테스트 파일은 대상 옆의 `__tests__/` 폴더에 `*.spec.js`로 둡니다.

```bash
npm run test                                   # 전체 1회
npx vitest run src/api                         # 경로로 고르기
npx vitest run -t "single-flight"              # 이름으로 고르기
npm run test:watch
```

- HTTP는 `src/test/mockAdapter.js`로 axios 어댑터를 바꿔 끼워 흉내 냅니다. handler가 `[status, data]`를 돌려주면 그 응답이 되고, `'network'`를 돌려주면 네트워크 오류가 됩니다. 실제 서버에는 요청하지 않습니다.
- `api/http`(토큰 부착, 401 재시도, single-flight, 에러 정규화), `stores/auth`, 주요 composable과 화면 로직을 테스트합니다. 화면 전용 로직은 순수 함수 모듈(`browseQuery.js`, `heatmap.js` 등)로 빼서 컴포넌트 없이 테스트합니다.
- 환경 변수와 전역 스텁은 `vi.stubEnv`, `vi.stubGlobal`을 쓰면 테스트가 끝날 때 자동으로 되돌아갑니다(`vite.config.js`의 `unstubEnvs`, `unstubGlobals`).
- CI는 `npm run lint`, `npm run test -- --run`, `npm run build`를 돌립니다.
