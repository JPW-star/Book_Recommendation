import { afterEach, describe, expect, it, vi } from 'vitest'
import { effectScope, nextTick, ref } from 'vue'

import { SPY_LOCK_MS, useSectionSpy } from '@/components/settings/useSectionSpy'

const IDS = ['s-profile', 's-password', 's-account']

/** IntersectionObserver 가짜 — observe 한 요소를 기억하고 fire() 로 콜백을 부른다. */
function stubIntersectionObserver() {
  const instances = []
  vi.stubGlobal(
    'IntersectionObserver',
    class {
      constructor(callback, options) {
        this.callback = callback
        this.options = options
        this.targets = []
        instances.push(this)
      }
      observe(el) {
        this.targets.push(el)
      }
      disconnect() {
        this.targets = []
      }
    },
  )
  const live = () => instances.filter((o) => o.targets.length)
  return {
    live,
    /** @param {Record<string, boolean>} states  섹션 id → 띠 안에 있는지 */
    fire(states) {
      const observer = live().at(-1)
      const entries = Object.entries(states).map(([id, isIntersecting]) => ({
        target: observer.targets.find((t) => t.id === id),
        isIntersecting,
      }))
      observer.callback(entries)
    },
  }
}

function makeContainer() {
  const root = document.createElement('div')
  IDS.forEach((id) => {
    const section = document.createElement('section')
    section.id = id
    root.appendChild(section)
  })
  document.body.appendChild(root)
  return root
}

function run(fn) {
  const scope = effectScope()
  const result = scope.run(fn)
  return { ...result, dispose: () => scope.stop() }
}

afterEach(() => {
  vi.useRealTimers()
  document.body.innerHTML = ''
})

describe('useSectionSpy', () => {
  it('띠에 걸린 섹션 중 문서 순서상 첫 번째를 현재로 본다', async () => {
    const io = stubIntersectionObserver()
    const container = ref(null)
    const spy = run(() => useSectionSpy(IDS, { container }))
    expect(spy.activeId.value).toBe('s-profile')

    container.value = makeContainer()
    await nextTick()
    expect(io.live()).toHaveLength(1)
    expect(io.live()[0].targets.map((t) => t.id)).toEqual(IDS)

    io.fire({ 's-profile': false, 's-password': true })
    expect(spy.activeId.value).toBe('s-password')

    io.fire({ 's-account': true })
    expect(spy.activeId.value).toBe('s-password')

    io.fire({ 's-password': false })
    expect(spy.activeId.value).toBe('s-account')

    // 섹션 사이 빈 곳(아무것도 띠에 없음)에서는 이전 값을 유지한다.
    io.fire({ 's-account': false })
    expect(spy.activeId.value).toBe('s-account')

    spy.dispose()
    expect(io.live()).toHaveLength(0)
  })

  it('메뉴로 고르면 바로 표시하고, 스크롤이 닿기 전 지나가는 섹션으로 바꾸지 않는다', async () => {
    vi.useFakeTimers()
    const io = stubIntersectionObserver()
    const spy = run(() => useSectionSpy(IDS, { container: makeContainer() }))
    await nextTick()

    spy.activate('s-account')
    expect(spy.activeId.value).toBe('s-account')

    // 부드러운 스크롤 중에 비밀번호 섹션을 지나간다.
    io.fire({ 's-profile': false, 's-password': true })
    expect(spy.activeId.value).toBe('s-account')

    // 목표에 닿으면 잠금이 풀리고 다시 스크롤을 따라간다.
    io.fire({ 's-password': false, 's-account': true })
    expect(spy.activeId.value).toBe('s-account')
    io.fire({ 's-password': true })
    expect(spy.activeId.value).toBe('s-password')
    spy.dispose()
  })

  it('목표에 끝내 닿지 않아도 잠시 뒤에는 다시 스크롤을 따라간다', async () => {
    vi.useFakeTimers()
    const io = stubIntersectionObserver()
    const spy = run(() => useSectionSpy(IDS, { container: makeContainer() }))
    await nextTick()

    spy.activate('s-account')
    io.fire({ 's-password': true })
    expect(spy.activeId.value).toBe('s-account')

    vi.advanceTimersByTime(SPY_LOCK_MS)
    expect(spy.activeId.value).toBe('s-password')
    spy.dispose()
  })

  it('IntersectionObserver 가 없으면 activate 로만 바뀐다(초기값은 해시)', async () => {
    vi.stubGlobal('IntersectionObserver', undefined)
    const spy = run(() => useSectionSpy(IDS, { container: makeContainer(), initial: 's-password' }))
    await nextTick()
    expect(spy.activeId.value).toBe('s-password')

    spy.activate('s-account')
    expect(spy.activeId.value).toBe('s-account')
    spy.activate('unknown')
    expect(spy.activeId.value).toBe('s-account')
    spy.dispose()
  })
})
