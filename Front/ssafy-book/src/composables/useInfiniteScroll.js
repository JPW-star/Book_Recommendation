import { nextTick, onBeforeUnmount, toValue, watch } from 'vue'

/**
 * sentinel 요소가 화면에 보이면 onLoadMore 를 부른다(IntersectionObserver).
 * 불러온 뒤에도 sentinel 이 계속 보이면 enabled 인 동안 이어서 부른다. 언마운트 시 정리한다.
 *
 * @param {import('vue').Ref<HTMLElement|null>} target  목록 끝에 둔 sentinel 요소 ref
 * @param {() => Promise<unknown>|unknown} onLoadMore
 * @param {{enabled?:import('vue').MaybeRefOrGetter<boolean>, rootMargin?:string}} [options]
 *   enabled 예: () => list.hasMore.value && !list.loading.value && !list.error.value
 * @returns {{stop:()=>void}}
 *
 * @example
 * const sentinel = ref(null)
 * useInfiniteScroll(sentinel, list.loadMore, { enabled: () => list.hasMore.value && !list.error.value })
 * // template: <div ref="sentinel" aria-hidden="true" />
 */
export function useInfiniteScroll(
  target,
  onLoadMore,
  { enabled = true, rootMargin = '320px' } = {},
) {
  let observer = null
  let element = null
  let visible = false
  let busy = false
  let stopped = false

  /**
   * sentinel 이 지금 실제로 (rootMargin 만큼 넓힌) 화면 안에 있는지 다시 잰다.
   * 불러온 직후에는 목록이 길어져 sentinel 이 밀려났는데 IntersectionObserver 콜백이 아직 오지 않아
   * `visible` 이 낡은 true 일 수 있다(그대로 믿으면 페이지를 두 번 받는다).
   */
  function measureVisible() {
    if (!element?.isConnected) return false
    // 이미 쌓인(아직 콜백으로 전달되지 않은) 관찰 결과가 있으면 그것이 가장 최신이다.
    const pending = observer?.takeRecords?.() ?? []
    if (pending.length) return pending[pending.length - 1].isIntersecting
    if (typeof element.getBoundingClientRect !== 'function') return visible
    const rect = element.getBoundingClientRect()
    const margin = Number.parseFloat(rootMargin) || 0
    const viewportHeight = window.innerHeight || document.documentElement.clientHeight || 0
    return rect.top <= viewportHeight + margin && rect.bottom >= -margin
  }

  async function maybeLoad() {
    if (stopped || busy || !visible || !toValue(enabled)) return
    busy = true
    try {
      await onLoadMore()
    } finally {
      busy = false
    }
    await nextTick()
    if (stopped) return
    // 화면이 충분히 차지 않아 sentinel 이 여전히 보일 때만 한 번 더(실제 위치로 다시 확인).
    visible = measureVisible()
    if (visible) requestAnimationFrame(() => maybeLoad())
  }

  function disconnect() {
    observer?.disconnect()
    observer = null
    element = null
    visible = false
  }

  function observe(el) {
    disconnect()
    if (!el || typeof IntersectionObserver === 'undefined') return
    element = el
    observer = new IntersectionObserver(
      (entries) => {
        visible = entries.some((entry) => entry.isIntersecting)
        maybeLoad()
      },
      { rootMargin },
    )
    observer.observe(el)
  }

  const stopWatchTarget = watch(target, (el) => observe(el), { immediate: true, flush: 'post' })
  const stopWatchEnabled = watch(
    () => toValue(enabled),
    (on) => {
      if (!on || busy) return
      // 로딩이 끝나 다시 켜진 순간의 visible 은 낡았을 수 있어 실제 위치로 다시 잰다.
      if (visible) visible = measureVisible()
      maybeLoad()
    },
  )

  function stop() {
    stopped = true
    stopWatchTarget()
    stopWatchEnabled()
    disconnect()
  }

  onBeforeUnmount(stop)

  return { stop }
}
