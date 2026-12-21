import { getCurrentScope, onScopeDispose, ref, toValue, watch } from 'vue'

/** 메뉴를 눌러 고른 섹션을 스크롤이 따라잡을 때까지 스크롤 스파이가 덮어쓰지 않는 최대 시간 */
export const SPY_LOCK_MS = 1000

/**
 * 스크롤 스파이 — 화면 위쪽 띠(헤더 아래 ~ 화면 45%)에 걸린 섹션 중 문서 순서상 첫 번째를 현재 섹션으로 본다
 * (IntersectionObserver). 페이지 끝까지 내리면 마지막 섹션이다(짧은 마지막 섹션은 띠에 닿지 않을 수 있다).
 * IntersectionObserver 가 없으면(jsdom·구형 브라우저) activate() 로만 바뀐다.
 *
 * @param {string[]} ids  섹션 요소 id (문서 순서)
 * @param {{
 *   container?: import('vue').MaybeRefOrGetter<HTMLElement|null>,
 *   initial?: string,
 *   rootMargin?: string,
 * }} [options]
 *   container: 섹션들을 담은 요소. 그려지거나 바뀌면 다시 관찰한다.
 * @returns {{activeId: import('vue').Ref<string>, activate: (id:string) => void, stop: () => void}}
 *   activate: 메뉴를 눌렀을 때 — 바로 그 섹션을 현재로 표시하고, 스크롤이 닿을 때까지(최대 SPY_LOCK_MS) 유지한다.
 */
export function useSectionSpy(
  ids,
  { container = null, initial, rootMargin = '-104px 0px -55% 0px' } = {},
) {
  const activeId = ref(ids.includes(initial) ? initial : ids[0])
  const visible = new Set()

  let observer = null
  let pending = null
  let pendingTimer = null
  let frame = 0
  let listening = false

  function clearPending() {
    pending = null
    clearTimeout(pendingTimer)
    pendingTimer = null
  }

  /** 문서가 스크롤 가능하고 맨 아래에 닿았는지 */
  function atBottom() {
    if (typeof window === 'undefined') return false
    const doc = document.documentElement
    if (!doc || doc.scrollHeight <= window.innerHeight) return false
    return window.innerHeight + window.scrollY >= doc.scrollHeight - 2
  }

  function update() {
    let next = ids.find((id) => visible.has(id)) ?? null
    if (atBottom()) next = ids[ids.length - 1]
    if (pending) {
      // 클릭한 섹션에 스크롤이 닿기 전에는 지나가는 섹션으로 바꾸지 않는다.
      if (next !== pending && !visible.has(pending)) return
      activeId.value = pending
      clearPending()
      return
    }
    if (next) activeId.value = next
  }

  function onScroll() {
    if (frame || typeof requestAnimationFrame !== 'function') return
    frame = requestAnimationFrame(() => {
      frame = 0
      update()
    })
  }

  function disconnect() {
    observer?.disconnect()
    observer = null
    visible.clear()
    if (listening) {
      window.removeEventListener('scroll', onScroll)
      listening = false
    }
    if (frame && typeof cancelAnimationFrame === 'function') cancelAnimationFrame(frame)
    frame = 0
  }

  function observe(root) {
    disconnect()
    if (!root || typeof IntersectionObserver === 'undefined') return
    const elements = ids.map((id) => root.querySelector(`[id="${id}"]`)).filter(Boolean)
    if (!elements.length) return
    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) visible.add(entry.target.id)
          else visible.delete(entry.target.id)
        })
        update()
      },
      { rootMargin },
    )
    elements.forEach((el) => observer.observe(el))
    window.addEventListener('scroll', onScroll, { passive: true })
    listening = true
  }

  /** @param {string} id */
  function activate(id) {
    if (!ids.includes(id)) return
    activeId.value = id
    clearPending()
    if (!observer) return
    pending = id
    pendingTimer = setTimeout(() => {
      pending = null
      pendingTimer = null
      update()
    }, SPY_LOCK_MS)
  }

  const stopWatch = watch(() => toValue(container), observe, { immediate: true, flush: 'post' })

  function stop() {
    stopWatch()
    clearPending()
    disconnect()
  }

  if (getCurrentScope()) onScopeDispose(stop)

  return { activeId, activate, stop }
}
