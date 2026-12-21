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
  let visible = false
  let busy = false
  let stopped = false

  async function maybeLoad() {
    if (stopped || busy || !visible || !toValue(enabled)) return
    busy = true
    try {
      await onLoadMore()
    } finally {
      busy = false
    }
    await nextTick()
    // 화면이 충분히 차지 않아 sentinel 이 여전히 보이면 한 번 더.
    if (visible) requestAnimationFrame(() => maybeLoad())
  }

  function disconnect() {
    observer?.disconnect()
    observer = null
    visible = false
  }

  function observe(el) {
    disconnect()
    if (!el || typeof IntersectionObserver === 'undefined') return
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
    (on) => on && maybeLoad(),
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
