/**
 * 도서 둘러보기(/books) 화면의 URL 쿼리 ↔ 상태 변환 (순수 함수).
 *
 * URL 이 유일한 상태 원천이다. 화면은 route.query 를 parseBrowseQuery() 로 읽고,
 * 바꿀 때는 buildBrowseQuery() 로 만든 쿼리로 router.push/replace 한다(뒤로·앞으로 가기 지원).
 *
 * URL: /books?q=검색어&category=3&ordering=-rating
 *  - 기본값(빈 검색어, 전체 카테고리, 인기순)은 URL 에 쓰지 않는다.
 *  - 잘못된 값(숫자가 아닌 category, 모르는 ordering)은 기본값으로 바꾼다.
 */
import { BOOK_ORDERING, DEFAULT_BOOK_ORDERING } from '@/utils/constants'

/** 검색어 입력 → URL 반영 지연 */
export const SEARCH_DEBOUNCE_MS = 300
export const MAX_SEARCH_LENGTH = 100

const ORDERING_VALUES = new Set(BOOK_ORDERING.map((option) => option.value))

const first = (value) => (Array.isArray(value) ? value[0] : value)

/**
 * 공백을 하나로 줄이고 앞뒤를 자른다. 너무 길면 자른다.
 * @param {unknown} value
 * @returns {string}
 */
export function normalizeSearch(value) {
  const raw = first(value)
  if (raw === null || raw === undefined) return ''
  return Array.from(String(raw).replace(/\s+/g, ' ').trim())
    .slice(0, MAX_SEARCH_LENGTH)
    .join('')
    .trim()
}

/** @returns {number|null} 양의 정수가 아니면 null */
function parseCategory(value) {
  const raw = first(value)
  if (raw === null || raw === undefined) return null
  const text = String(raw).trim()
  if (!/^\d+$/.test(text)) return null
  const id = Number(text)
  return Number.isSafeInteger(id) && id > 0 ? id : null
}

function parseOrdering(value) {
  const raw = first(value)
  return ORDERING_VALUES.has(raw) ? raw : DEFAULT_BOOK_ORDERING
}

/**
 * @typedef {{q:string, category:number|null, ordering:string}} BrowseState
 */

/**
 * route.query → 화면 상태
 * @param {Record<string, unknown>} [query]
 * @returns {BrowseState}
 */
export function parseBrowseQuery(query = {}) {
  return {
    q: normalizeSearch(query?.q),
    category: parseCategory(query?.category),
    ordering: parseOrdering(query?.ordering),
  }
}

/**
 * 화면 상태 → route.query (기본값은 생략)
 * @param {Partial<BrowseState>} state
 * @returns {Record<string, string>}
 */
export function buildBrowseQuery(state = {}) {
  const query = {}
  const q = normalizeSearch(state.q)
  const category = parseCategory(state.category)
  const ordering = parseOrdering(state.ordering)
  if (q) query.q = q
  if (category) query.category = String(category)
  if (ordering !== DEFAULT_BOOK_ORDERING) query.ordering = ordering
  return query
}

/**
 * 현재 상태에 patch 를 적용한 다음 쿼리. 바뀐 것이 없으면 null (불필요한 네비게이션 방지).
 * @param {BrowseState} current
 * @param {Partial<BrowseState>} patch
 * @returns {Record<string, string>|null}
 */
export function nextBrowseQuery(current, patch) {
  const before = buildBrowseQuery(current)
  const after = buildBrowseQuery({ ...current, ...patch })
  return isSameQuery(before, after) ? null : after
}

/** 두 쿼리 객체가 같은지(키 순서 무관) */
export function isSameQuery(a = {}, b = {}) {
  const keysA = Object.keys(a)
  if (keysA.length !== Object.keys(b).length) return false
  return keysA.every((key) => String(a[key]) === String(b[key]))
}

/**
 * 화면 상태 → GET /books/ 파라미터 (명세 §4.4: search, category, ordering)
 * @param {BrowseState} state
 */
export function toApiParams(state) {
  const params = { ordering: parseOrdering(state.ordering) }
  const q = normalizeSearch(state.q)
  const category = parseCategory(state.category)
  if (q) params.search = q
  if (category) params.category = category
  return params
}

/** 기본 상태가 아니면 true (필터 초기화 버튼 표시용) */
export function isFiltered(state) {
  return Object.keys(buildBrowseQuery(state)).length > 0
}

/** 검색어나 카테고리로 좁혔는지 (정렬만 바꾼 것은 제외) */
export function isNarrowed(state) {
  return Boolean(normalizeSearch(state.q) || parseCategory(state.category))
}

/**
 * 페이지 제목(h1·문서 제목)
 * @param {BrowseState} state
 * @param {string} [categoryName]
 */
export function describeBrowse(state, categoryName = '') {
  const q = normalizeSearch(state.q)
  if (q && categoryName) return `${categoryName} · ‘${q}’ 검색 결과`
  if (q) return `‘${q}’ 검색 결과`
  if (categoryName) return `${categoryName} 도서`
  return '도서 둘러보기'
}
