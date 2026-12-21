import { mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { defineComponent, h, nextTick, ref } from 'vue'

import { useInfiniteScroll } from '@/composables/useInfiniteScroll'
import { tick } from '@/test/mockAdapter'

/** 테스트가 직접 교차 여부를 알려 주는 가짜 IntersectionObserver */
let observers = []
class FakeObserver {
  constructor(callback, options) {
    this.callback = callback
    this.options = options
    this.records = []
    observers.push(this)
  }
  observe(el) {
    this.el = el
  }
  disconnect() {}
  takeRecords() {
    const records = this.records
    this.records = []
    return records
  }
  fire(isIntersecting) {
    this.callback([{ isIntersecting, target: this.el }])
  }
}

function rectAt(top) {
  return { top, bottom: top + 1, left: 0, right: 10, width: 10, height: 1, x: 0, y: top }
}

function mountWith(onLoadMore, { enabled = () => true } = {}) {
  const Comp = defineComponent({
    setup() {
      const sentinel = ref(null)
      useInfiniteScroll(sentinel, onLoadMore, { enabled, rootMargin: '100px' })
      return () => h('div', { ref: sentinel, class: 'sentinel' })
    },
  })
  return mount(Comp, { attachTo: document.body })
}

let wrapper
beforeEach(() => {
  observers = []
  vi.stubGlobal('IntersectionObserver', FakeObserver)
  vi.stubGlobal('requestAnimationFrame', (cb) => setTimeout(cb, 0))
  vi.stubGlobal('innerHeight', 800)
})
afterEach(() => {
  wrapper?.unmount()
  vi.restoreAllMocks()
})

describe('useInfiniteScroll', () => {
  it('불러온 뒤 sentinel 이 화면 밖으로 밀려났으면 다시 부르지 않는다(낡은 visible 무시)', async () => {
    let top = 500
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => rectAt(top))
    const load = vi.fn(async () => {
      // 목록이 길어져 sentinel 이 아래로 내려갔지만 observer 콜백은 아직 오지 않았다.
      top = 3000
    })
    wrapper = mountWith(load)
    await nextTick()

    observers[0].fire(true)
    await tick(10)

    expect(load).toHaveBeenCalledTimes(1)
  })

  it('불러온 뒤에도 sentinel 이 실제로 보이면 한 번 더 부른다', async () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => rectAt(850))
    let calls = 0
    const load = vi.fn(async () => {
      calls += 1
    })
    wrapper = mountWith(load, { enabled: () => calls < 2 })
    await nextTick()

    observers[0].fire(true)
    await tick(20)

    // 850 ≤ 800 + rootMargin(100) → 아직 보임 → 두 번째 호출, 그 뒤 enabled=false 로 멈춤
    expect(load).toHaveBeenCalledTimes(2)
  })

  it('takeRecords 에 쌓인 최신 관찰 결과(안 보임)를 우선한다', async () => {
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => rectAt(0))
    const load = vi.fn(async () => {
      observers[0].records.push({ isIntersecting: false })
    })
    wrapper = mountWith(load)
    await nextTick()

    observers[0].fire(true)
    await tick(10)

    expect(load).toHaveBeenCalledTimes(1)
  })

  it('enabled 가 다시 켜질 때도 실제 위치를 확인한다', async () => {
    let top = 0
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => rectAt(top))
    const enabled = ref(true)
    const load = vi.fn(async () => {
      enabled.value = false
      top = 5000
    })
    wrapper = mountWith(load, { enabled: () => enabled.value })
    await nextTick()

    observers[0].fire(true)
    await tick(10)
    enabled.value = true
    await nextTick()
    await tick(10)

    expect(load).toHaveBeenCalledTimes(1)
  })
})
