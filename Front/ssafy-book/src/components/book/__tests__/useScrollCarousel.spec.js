import { afterEach, describe, expect, it, vi } from 'vitest'
import { effectScope, nextTick, ref } from 'vue'

import { useScrollCarousel } from '@/components/book/useScrollCarousel'

/** jsdom 에는 레이아웃이 없으므로 스크롤 크기를 직접 정한다. */
function makeTrack({ scrollWidth = 1000, clientWidth = 400 } = {}) {
  const el = document.createElement('ul')
  const size = { scrollWidth, clientWidth, scrollLeft: 0 }
  Object.defineProperties(el, {
    scrollWidth: { configurable: true, get: () => size.scrollWidth },
    clientWidth: { configurable: true, get: () => size.clientWidth },
    scrollLeft: {
      configurable: true,
      get: () => size.scrollLeft,
      set: (value) => {
        size.scrollLeft = Math.min(Math.max(value, 0), size.scrollWidth - size.clientWidth)
      },
    },
  })
  el.scrollBy = vi.fn(({ left }) => {
    el.scrollLeft = el.scrollLeft + left
    el.dispatchEvent(new Event('scroll'))
  })
  return { el, size }
}

let scope

function setup(track) {
  scope = effectScope()
  return scope.run(() => useScrollCarousel(track))
}

afterEach(() => {
  scope?.stop()
  vi.useRealTimers()
})

describe('useScrollCarousel', () => {
  it('처음에는 이전 버튼이 비활성, 다음 버튼이 활성', () => {
    const { el } = makeTrack()
    const carousel = setup(ref(el))

    expect(carousel.canPrev.value).toBe(false)
    expect(carousel.canNext.value).toBe(true)
  })

  it('내용이 한 화면에 다 들어가면 두 버튼 모두 비활성', () => {
    const { el } = makeTrack({ scrollWidth: 400, clientWidth: 400 })
    const carousel = setup(ref(el))

    expect(carousel.canPrev.value).toBe(false)
    expect(carousel.canNext.value).toBe(false)
  })

  it('next() 는 보이는 폭의 85%만큼 이동하고 끝에 닿으면 다음 버튼이 비활성된다', async () => {
    vi.useFakeTimers()
    const { el } = makeTrack()
    const carousel = setup(ref(el))

    carousel.next()
    expect(el.scrollBy).toHaveBeenLastCalledWith({ left: 340, behavior: 'smooth' })
    await vi.advanceTimersByTimeAsync(20)
    expect(carousel.canPrev.value).toBe(true)
    expect(carousel.canNext.value).toBe(true)

    carousel.next()
    await vi.advanceTimersByTimeAsync(20)
    expect(el.scrollLeft).toBe(600)
    expect(carousel.canNext.value).toBe(false)

    // 끝에서는 더 움직이지 않는다
    carousel.next()
    expect(el.scrollBy).toHaveBeenCalledTimes(2)

    carousel.prev()
    expect(el.scrollBy).toHaveBeenLastCalledWith({ left: -340, behavior: 'smooth' })
  })

  it('처음 위치에서 prev() 는 아무것도 하지 않는다', () => {
    const { el } = makeTrack()
    const carousel = setup(ref(el))

    carousel.prev()
    expect(el.scrollBy).not.toHaveBeenCalled()
  })

  it('움직임 줄이기 설정이면 smooth 스크롤을 쓰지 않는다', () => {
    const original = window.matchMedia
    window.matchMedia = vi.fn((query) => ({ matches: query.includes('reduce'), media: query }))
    try {
      const { el } = makeTrack()
      const carousel = setup(ref(el))

      carousel.next()
      expect(el.scrollBy).toHaveBeenLastCalledWith({ left: 340, behavior: 'auto' })
    } finally {
      window.matchMedia = original
    }
  })

  it('목록이 나중에 생기면(ref 변경) 그때 상태를 계산하고, 사라지면 비활성', async () => {
    const track = ref(null)
    const carousel = setup(track)
    expect(carousel.canNext.value).toBe(false)

    track.value = makeTrack().el
    await nextTick()
    expect(carousel.canNext.value).toBe(true)

    track.value = null
    await nextTick()
    expect(carousel.canNext.value).toBe(false)
  })

  it('update() 로 내용 변화(데이터 로딩 후)를 반영한다', () => {
    const { el, size } = makeTrack({ scrollWidth: 400, clientWidth: 400 })
    const carousel = setup(ref(el))
    expect(carousel.canNext.value).toBe(false)

    size.scrollWidth = 1200
    carousel.update()
    expect(carousel.canNext.value).toBe(true)
  })
})
