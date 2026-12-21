# Book the Garden — Frontend

Vue 3 (`<script setup>`) + Vite 7 + vue-router 4 + Pinia 3 + axios. 설계 기준은 `docs/REFACTOR_SPEC.md` §6.

## 시작하기

```sh
npm install
cp .env.example .env.local   # VITE_GOOGLE_CLIENT_ID 등을 채운다(선택)
npm run dev                  # http://localhost:5173 — /api 는 http://127.0.0.1:8000 으로 프록시
```

| 스크립트                            | 설명                                                    |
| ----------------------------------- | ------------------------------------------------------- |
| `npm run dev` / `build` / `preview` | 개발 서버 / 프로덕션 빌드 / 빌드 미리보기               |
| `npm run lint` / `lint:fix`         | ESLint (flat config, eslint-plugin-vue + prettier 호환) |
| `npm run format` / `format:check`   | Prettier (2칸, 작은따옴표, 세미콜론 없음, 100자)        |
| `npm run test` / `test:watch`       | Vitest + @vue/test-utils + jsdom                        |

## 환경 변수

- `VITE_API_BASE_URL` — 비워 두면 같은 오리진(`/api/v1`)으로 요청한다(dev 는 Vite 프록시).
- `VITE_GOOGLE_CLIENT_ID` — 없으면 구글 로그인 버튼을 숨긴다.

## 구조 요약

- `src/api/` — `http.js`(axios 인스턴스, Bearer 부착, 401 → refresh single-flight → 재시도, `ApiError` 정규화) + 도메인별 모듈
- `src/stores/` — `auth`(access 토큰은 메모리에만), `notifications`(읽지 않은 수, 60초 폴링), `books`(카테고리 캐시), `ui`(토스트·확인창)
- `src/composables/` — `useAsync`, `usePaginatedList`, `useInfiniteScroll`, `useToast`, `useConfirm`, `useRequireAuth`, `useGoogleSignIn` …
- `src/components/common|layout|book|thread` — 공용 컴포넌트(각 파일 상단 주석에 props/slots/emits)
- `src/assets/styles/tokens.css` — 디자인 토큰. 컴포넌트에서 hex 색을 직접 쓰지 않는다.
