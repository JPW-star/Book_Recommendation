import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import { defineComponent, h, ref } from 'vue'

import TabNav from '@/components/common/TabNav.vue'

const TABS = [
  { value: 'recommend', label: '추천 받기' },
  { value: 'history', label: '추천 기록' },
  { value: 'stats', label: '통계' },
]

/** v-model 로 묶은 부모. 선택된 탭의 패널만 그린다(AiView·NotificationsView 와 같은 방식). */
function mountTabs(props = {}) {
  const selected = ref('recommend')
  const Host = defineComponent({
    setup: () => () => [
      h(TabNav, {
        tabs: TABS,
        idPrefix: 'ai',
        ariaLabel: 'AI 추천 메뉴',
        modelValue: selected.value,
        'onUpdate:modelValue': (value) => (selected.value = value),
        ...props,
      }),
      h('div', { id: `ai-panel-${selected.value}`, role: 'tabpanel' }),
    ],
  })
  const wrapper = mount(Host, { attachTo: document.body })
  return { wrapper, selected }
}

const tabs = (wrapper) => wrapper.findAll('[role="tab"]')

describe('TabNav aria-controls', () => {
  it('선택된 탭만 aria-controls 를 갖고, 그 id 의 패널이 DOM 에 있다', async () => {
    const { wrapper } = mountTabs()

    const [first, second, third] = tabs(wrapper)
    expect(first.attributes('aria-controls')).toBe('ai-panel-recommend')
    expect(second.attributes('aria-controls')).toBeUndefined()
    expect(third.attributes('aria-controls')).toBeUndefined()
    // 가리키는 패널은 실제로 있다
    expect(document.getElementById(first.attributes('aria-controls'))).not.toBeNull()

    wrapper.unmount()
  })

  it('방향키로 이동하면 선택과 aria-controls 가 함께 옮겨 간다', async () => {
    const { wrapper, selected } = mountTabs()

    await tabs(wrapper)[0].trigger('keydown', { key: 'ArrowRight' })

    expect(selected.value).toBe('history')
    const [first, second] = tabs(wrapper)
    expect(second.attributes('aria-selected')).toBe('true')
    expect(second.attributes('tabindex')).toBe('0')
    expect(second.attributes('aria-controls')).toBe('ai-panel-history')
    expect(first.attributes('aria-controls')).toBeUndefined()
    // 모든 aria-controls 는 존재하는 요소를 가리킨다
    for (const tab of tabs(wrapper)) {
      const id = tab.attributes('aria-controls')
      if (id) expect(document.getElementById(id)).not.toBeNull()
    }

    await tabs(wrapper)[1].trigger('keydown', { key: 'End' })
    expect(selected.value).toBe('stats')

    wrapper.unmount()
  })

  it('클릭으로 고르면 change 를 내보낸다', async () => {
    const { wrapper, selected } = mountTabs()

    await tabs(wrapper)[2].trigger('click')

    expect(selected.value).toBe('stats')
    expect(wrapper.findComponent(TabNav).emitted('change')).toEqual([['stats']])
    wrapper.unmount()
  })

  it('allPanelsRendered 면 모든 탭이 자기 패널을 가리킨다', () => {
    const { wrapper } = mountTabs({ allPanelsRendered: true })

    expect(tabs(wrapper).map((t) => t.attributes('aria-controls'))).toEqual([
      'ai-panel-recommend',
      'ai-panel-history',
      'ai-panel-stats',
    ])
    wrapper.unmount()
  })
})
