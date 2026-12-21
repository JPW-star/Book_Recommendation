import { computed, getCurrentScope, onScopeDispose, ref, shallowRef, toValue, watch } from 'vue'

import { normalizeError } from '@/api/http'

/**
 * DRF 페이지네이션(`{count, next, previous, results}`, `?page=`) 목록 상태.
 *
 * - mode 'append'  : loadMore() 가 다음 페이지를 이어 붙인다(무한 스크롤, useInfiniteScroll 과 함께).
 * - mode 'replace' : goTo(page) 가 해당 페이지로 바꾼다(Pagination 컴포넌트와 함께).
 * - params(ref/getter/객체)가 바뀌면 자동으로 1페이지부터 다시 불러온다. 이전 요청은 abort 된다.
 * - 항목은 id(getKey)로 중복을 없앤다(먼저 온 것을 남긴다). 페이지 번호 방식이라 그 사이 새 글이 앞에 생기면
 *   다음 페이지에 이미 받은 항목이 다시 오는데, 이것이 화면의 :key 중복이 되지 않게 한다.
 * - removeItem 으로 지운 항목 수를 기억한다. 서버에서도 지워졌다면 뒤 페이지가 그만큼 앞으로 당겨지므로,
 *   다음 loadMore 는 '다음에 올 첫 항목'이 들어 있는 페이지부터 다시 받아 겹치는 부분을 걸러 내고 이어 간다.
 *   그래서 지운 만큼 항목을 건너뛰지 않는다.
 * - isEmpty 는 '불러왔고 항목이 없고 더 받을 페이지도 없음'이다. 지워서 비었지만 다음 페이지가 있으면 false.
 *
 * @template T
 * @param {(params:Record<string,any>, config:{signal:AbortSignal}) => Promise<{count:number,next:string|null,results:T[]}>} fetcher
 *   예: (params, config) => listBooks(params, config)
 * @param {{params?:import('vue').MaybeRefOrGetter<Record<string,any>>, pageSize?:number,
 *   mode?:'append'|'replace', immediate?:boolean, initialPage?:number,
 *   getKey?:(item:T) => unknown}} [options]  getKey 기본값은 item.id (null/undefined 면 중복 검사 안 함)
 *
 * @example
 * const list = usePaginatedList(listBooks, { params: () => ({ search: route.query.q }) })
 * // template: list.items, list.loading, list.hasMore, list.loadMore()
 */
export function usePaginatedList(
  fetcher,
  {
    params = {},
    pageSize = 20,
    mode = 'append',
    immediate = true,
    initialPage = 1,
    getKey = (item) => item?.id,
  } = {},
) {
  /** @type {import('vue').ShallowRef<T[]>} */
  const items = shallowRef([])
  const count = ref(0)
  const page = ref(0)
  const hasMore = ref(true)
  const loading = ref(false)
  const error = shallowRef(null)
  const loaded = ref(false)

  const totalPages = computed(() => Math.max(1, Math.ceil(count.value / pageSize)))
  const isEmpty = computed(
    () => loaded.value && !loading.value && items.value.length === 0 && !hasMore.value,
  )

  let controller = null
  /** 마지막으로 페이지를 받은 뒤 removeItem 으로 지운 항목 수(다음 페이지 위치 보정용) */
  let removed = 0

  /** existing 뒤에 incoming 을 붙이되 같은 key 는 처음 것만 남긴다. key 가 없으면 그대로 둔다. */
  function mergeUnique(existing, incoming) {
    const seen = new Set()
    const out = []
    for (const item of [...existing, ...incoming]) {
      const key = getKey(item)
      if (key !== null && key !== undefined) {
        if (seen.has(key)) continue
        seen.add(key)
      }
      out.push(item)
    }
    return out
  }

  /** @returns {Promise<boolean>} 이 호출의 결과가 반영됐으면 true(취소·오래된 응답·에러면 false) */
  async function fetchPage(targetPage, { append }) {
    controller?.abort()
    const current = new AbortController()
    controller = current
    loading.value = true
    error.value = null
    try {
      const data = await fetcher(
        { ...toValue(params), page: targetPage, page_size: pageSize },
        { signal: current.signal },
      )
      if (current !== controller) return false
      const results = data?.results ?? []
      items.value = mergeUnique(append ? items.value : [], results)
      count.value = data?.count ?? results.length
      page.value = targetPage
      hasMore.value = Boolean(data?.next)
      loaded.value = true
      removed = 0
      return true
    } catch (e) {
      if (current !== controller) return false
      const normalized = normalizeError(e)
      if (normalized.isCanceled) return false
      error.value = normalized
      // 존재하지 않는 페이지(404)면 더 불러오지 않는다.
      if (normalized.status === 404) hasMore.value = false
      return false
    } finally {
      if (current === controller) {
        loading.value = false
        controller = null
      }
    }
  }

  /**
   * 다음 페이지를 이어 붙인다(append 모드). 로딩 중이거나 더 없으면 아무것도 하지 않는다.
   * 그 사이 removeItem 으로 지운 항목이 있으면, 지운 만큼 앞당겨진 위치의 페이지를 먼저 다시 받아
   * 겹치는 항목을 걸러 내고(빠질 뻔한 항목을 채움) 다음 페이지까지 이어서 받는다.
   */
  async function loadMore() {
    if (loading.value || !hasMore.value || error.value) return
    const append = mode === 'append' && page.value > 0
    if (append && removed > 0) {
      // 아직 안 받은 첫 항목의 서버 쪽 위치(0부터) = 받은 페이지 끝 - 지운 수
      const offset = Math.max(0, page.value * pageSize - removed)
      const refill = Math.floor(offset / pageSize) + 1
      const ok = await fetchPage(refill, { append: true })
      if (!ok || !hasMore.value) return
    }
    await fetchPage(page.value + 1, { append })
  }

  /** 특정 페이지로 이동(replace 모드). */
  function goTo(target) {
    const next = Math.min(Math.max(1, Number(target) || 1), totalPages.value || 1)
    return fetchPage(next, { append: false })
  }

  /** 처음부터 다시 불러온다. replace 모드에서는 keepPage=true 로 현재 페이지를 다시 불러올 수 있다. */
  function reload({ keepPage = false } = {}) {
    const target = keepPage && page.value > 0 ? page.value : initialPage
    if (!keepPage || mode === 'append') {
      items.value = []
      hasMore.value = true
      loaded.value = false
    }
    return fetchPage(target, { append: false })
  }

  /** 에러 후 같은 요청을 다시 시도한다. */
  function retry() {
    error.value = null
    return page.value === 0 ? reload() : mode === 'append' ? loadMore() : reload({ keepPage: true })
  }

  /** 낙관적 업데이트용: 목록의 항목을 바꾸거나 지운다. */
  function updateItem(predicate, updater) {
    items.value = items.value.map((item) => (predicate(item) ? updater(item) : item))
  }
  /**
   * 목록에서 항목을 뺀다(서버에서도 사라졌거나 이 목록 조건에서 빠진 항목). 뺀 수만큼 count 를 줄이고,
   * 다음 loadMore 가 페이지 위치를 보정하도록 기억한다. @returns {number} 뺀 항목 수
   */
  function removeItem(predicate) {
    const before = items.value.length
    items.value = items.value.filter((item) => !predicate(item))
    const diff = before - items.value.length
    count.value = Math.max(0, count.value - diff)
    removed += diff
    return diff
  }

  watch(
    () => JSON.stringify(toValue(params)),
    () => reload(),
    { immediate: false },
  )

  if (getCurrentScope()) onScopeDispose(() => controller?.abort())

  if (immediate) fetchPage(initialPage, { append: false })

  return {
    items,
    count,
    page,
    totalPages,
    hasMore,
    loading,
    error,
    loaded,
    isEmpty,
    loadMore,
    goTo,
    reload,
    retry,
    updateItem,
    removeItem,
  }
}
