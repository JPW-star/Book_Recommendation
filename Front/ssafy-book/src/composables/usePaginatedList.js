import { computed, getCurrentScope, onScopeDispose, ref, shallowRef, toValue, watch } from 'vue'

import { normalizeError } from '@/api/http'

/**
 * DRF 페이지네이션(`{count, next, previous, results}`, `?page=`) 목록 상태.
 *
 * - mode 'append'  : loadMore() 가 다음 페이지를 이어 붙인다(무한 스크롤, useInfiniteScroll 과 함께).
 * - mode 'replace' : goTo(page) 가 해당 페이지로 바꾼다(Pagination 컴포넌트와 함께).
 * - params(ref/getter/객체)가 바뀌면 자동으로 1페이지부터 다시 불러온다. 이전 요청은 abort 된다.
 *
 * @template T
 * @param {(params:Record<string,any>, config:{signal:AbortSignal}) => Promise<{count:number,next:string|null,results:T[]}>} fetcher
 *   예: (params, config) => listBooks(params, config)
 * @param {{params?:import('vue').MaybeRefOrGetter<Record<string,any>>, pageSize?:number,
 *   mode?:'append'|'replace', immediate?:boolean, initialPage?:number}} [options]
 *
 * @example
 * const list = usePaginatedList(listBooks, { params: () => ({ search: route.query.q }) })
 * // template: list.items, list.loading, list.hasMore, list.loadMore()
 */
export function usePaginatedList(
  fetcher,
  { params = {}, pageSize = 20, mode = 'append', immediate = true, initialPage = 1 } = {},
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
  const isEmpty = computed(() => loaded.value && !loading.value && items.value.length === 0)

  let controller = null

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
      if (current !== controller) return
      const results = data?.results ?? []
      items.value = append ? [...items.value, ...results] : results
      count.value = data?.count ?? results.length
      page.value = targetPage
      hasMore.value = Boolean(data?.next)
      loaded.value = true
    } catch (e) {
      if (current !== controller) return
      const normalized = normalizeError(e)
      if (normalized.isCanceled) return
      error.value = normalized
      // 존재하지 않는 페이지(404)면 더 불러오지 않는다.
      if (normalized.status === 404) hasMore.value = false
    } finally {
      if (current === controller) {
        loading.value = false
        controller = null
      }
    }
  }

  /** 다음 페이지를 이어 붙인다(append 모드). 로딩 중이거나 더 없으면 아무것도 하지 않는다. */
  function loadMore() {
    if (loading.value || !hasMore.value || error.value) return Promise.resolve()
    return fetchPage(page.value + 1, { append: mode === 'append' && page.value > 0 })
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
  function removeItem(predicate) {
    const before = items.value.length
    items.value = items.value.filter((item) => !predicate(item))
    count.value = Math.max(0, count.value - (before - items.value.length))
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
