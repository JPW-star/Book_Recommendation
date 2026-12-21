import { getCurrentScope, onScopeDispose, ref, watch } from 'vue'

const raf = (cb) =>
  typeof requestAnimationFrame === 'function' ? requestAnimationFrame(cb) : setTimeout(cb, 16)
const cancelRaf = (id) =>
  typeof cancelAnimationFrame === 'function' ? cancelAnimationFrame(id) : clearTimeout(id)

/** 사용자가 움직임 줄이기를 켰으면 smooth 스크롤을 쓰지 않는다. */
export function prefersReducedMotion() {
  return (
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  )
}

/**
 * 가로 스크롤 목록(scroll-snap)의 이전/다음 버튼 상태와 동작. 자동 넘김은 하지 않는다(WCAG 2.2.2).
 *
 * - canPrev/canNext: 스크롤 위치에 따라 갱신(scroll 이벤트는 rAF 로 묶고, 크기 변화는 ResizeObserver).
 * - prev()/next(): 보이는 폭의 85%씩 이동. 끝에서는 아무것도 하지 않는다.
 * - 목록 내용이 바뀌면(데이터 로딩 후) 호출한 쪽이 update() 를 불러 준다.
 *
 * @param {import('vue').Ref<HTMLElement|null>} track  overflow-x 스크롤 컨테이너
 * @param {{step?:number, threshold?:number}} [options]
 */
export function useScrollCarousel(track, { step = 0.85, threshold = 2 } = {}) {
  const canPrev = ref(false)
  const canNext = ref(false)

  let frame = 0
  let current = null
  let resizeObserver = null

  function update() {
    const el = track.value
    if (!el) {
      canPrev.value = false
      canNext.value = false
      return
    }
    const max = el.scrollWidth - el.clientWidth
    canPrev.value = el.scrollLeft > threshold
    canNext.value = max - el.scrollLeft > threshold
  }

  function onScroll() {
    if (frame) return
    frame = raf(() => {
      frame = 0
      update()
    })
  }

  function scrollByPage(direction) {
    const el = track.value
    if (!el) return
    const left = Math.max(Math.round(el.clientWidth * step), 1) * direction
    if (typeof el.scrollBy === 'function') {
      el.scrollBy({ left, behavior: prefersReducedMotion() ? 'auto' : 'smooth' })
    } else {
      el.scrollLeft += left
    }
    onScroll()
  }

  function prev() {
    if (canPrev.value) scrollByPage(-1)
  }

  function next() {
    if (canNext.value) scrollByPage(1)
  }

  function detach() {
    current?.removeEventListener('scroll', onScroll)
    resizeObserver?.disconnect()
    resizeObserver = null
    if (frame) cancelRaf(frame)
    frame = 0
    current = null
  }

  function attach(el) {
    detach()
    current = el ?? null
    if (el) {
      el.addEventListener('scroll', onScroll, { passive: true })
      if (typeof ResizeObserver !== 'undefined') {
        resizeObserver = new ResizeObserver(() => update())
        resizeObserver.observe(el)
      }
    }
    update()
  }

  const stop = watch(track, attach, { immediate: true, flush: 'post' })

  if (getCurrentScope()) {
    onScopeDispose(() => {
      stop()
      detach()
    })
  }

  return { canPrev, canNext, prev, next, update }
}
