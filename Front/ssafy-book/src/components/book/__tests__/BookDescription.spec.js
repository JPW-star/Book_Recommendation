import { mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick } from 'vue'

import BookDescription from '@/components/book/BookDescription.vue'

/** jsdom 은 레이아웃이 없으므로 본문의 scrollHeight/clientHeight 를 직접 정한다. */
const layout = { scrollHeight: 0, clientHeight: 0 }
const originals = {}

function stubLayout() {
  for (const key of ['scrollHeight', 'clientHeight']) {
    originals[key] = Object.getOwnPropertyDescriptor(HTMLElement.prototype, key)
    Object.defineProperty(HTMLElement.prototype, key, {
      configurable: true,
      get() {
        return this.classList?.contains('description__body') ? layout[key] : 0
      },
    })
  }
}

function restoreLayout() {
  for (const [key, descriptor] of Object.entries(originals)) {
    if (descriptor) Object.defineProperty(HTMLElement.prototype, key, descriptor)
    else delete HTMLElement.prototype[key]
  }
}

/** ResizeObserver 를 가짜로 두고 콜백을 직접 부른다. */
function stubResizeObserver() {
  const observers = []
  vi.stubGlobal(
    'ResizeObserver',
    class {
      constructor(callback) {
        this.callback = callback
        this.targets = []
        observers.push(this)
      }
      observe(el) {
        this.targets.push(el)
      }
      disconnect() {
        this.targets = []
      }
    },
  )
  return {
    resize: () => observers.forEach((o) => o.targets.length && o.callback([])),
    active: () => observers.filter((o) => o.targets.length),
  }
}

const LONG = '가나다라마바사 '.repeat(60)
const toggle = (wrapper) => wrapper.find('button.description__toggle')

let wrapper

beforeEach(() => {
  stubLayout()
})

afterEach(() => {
  wrapper?.unmount()
  wrapper = null
  restoreLayout()
})

describe('BookDescription — 실제로 잘릴 때만 더 보기', () => {
  it('글자가 많아도 5줄 안에 다 들어가면 버튼이 없다', async () => {
    Object.assign(layout, { scrollHeight: 140, clientHeight: 140 })
    wrapper = mount(BookDescription, { props: { text: LONG } })
    await nextTick()

    expect(toggle(wrapper).exists()).toBe(false)
  })

  it('잘리면 더 보기 → 펼치기 → 접기', async () => {
    Object.assign(layout, { scrollHeight: 400, clientHeight: 140 })
    wrapper = mount(BookDescription, { props: { text: LONG } })
    await nextTick()

    const body = wrapper.find('.description__body')
    expect(toggle(wrapper).text()).toBe('더 보기')
    expect(toggle(wrapper).attributes('aria-expanded')).toBe('false')
    expect(toggle(wrapper).attributes('aria-controls')).toBe(body.attributes('id'))
    expect(body.classes()).toContain('is-collapsed')

    await toggle(wrapper).trigger('click')
    expect(toggle(wrapper).text()).toBe('접기')
    expect(toggle(wrapper).attributes('aria-expanded')).toBe('true')
    expect(wrapper.find('.description__body').classes()).not.toContain('is-collapsed')

    await toggle(wrapper).trigger('click')
    await nextTick()
    expect(toggle(wrapper).text()).toBe('더 보기')
  })

  it('짧은 글이라도 줄바꿈이 많아 잘리면 버튼을 보여 준다', async () => {
    Object.assign(layout, { scrollHeight: 300, clientHeight: 140 })
    wrapper = mount(BookDescription, { props: { text: '1장\n2장\n3장\n4장\n5장\n6장\n7장' } })
    await nextTick()

    expect(toggle(wrapper).exists()).toBe(true)
  })

  it('화면 폭이 바뀌어 더 이상 잘리지 않으면(ResizeObserver) 버튼을 숨긴다', async () => {
    const ro = stubResizeObserver()
    Object.assign(layout, { scrollHeight: 400, clientHeight: 140 })
    wrapper = mount(BookDescription, { props: { text: LONG } })
    await nextTick()
    expect(toggle(wrapper).exists()).toBe(true)
    expect(ro.active()).toHaveLength(1)

    Object.assign(layout, { scrollHeight: 140, clientHeight: 140 })
    ro.resize()
    await nextTick()
    expect(toggle(wrapper).exists()).toBe(false)

    wrapper.unmount()
    wrapper = null
    expect(ro.active()).toHaveLength(0)
  })

  it('소개가 없으면 안내 문구만 보여 준다', () => {
    wrapper = mount(BookDescription, { props: { text: '   ' } })
    expect(wrapper.text()).toContain('등록된 소개가 없어요.')
    expect(toggle(wrapper).exists()).toBe(false)
  })
})
