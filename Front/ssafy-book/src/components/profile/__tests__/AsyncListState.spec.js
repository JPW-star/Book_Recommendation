import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'
import { reactive } from 'vue'

import AsyncListState from '@/components/profile/AsyncListState.vue'

function list(overrides = {}) {
  return reactive({
    items: [],
    loaded: true,
    loading: false,
    error: null,
    hasMore: false,
    loadMore: vi.fn(),
    retry: vi.fn(),
    ...overrides,
  })
}

const mountState = (state) =>
  mount(AsyncListState, {
    props: { list: state, emptyTitle: '비어 있어요', manual: true },
    slots: { default: '<ul class="rows"></ul>' },
  })

describe('AsyncListState', () => {
  it('항목을 모두 지웠어도 다음 페이지가 있으면 빈 안내 대신 더 보기를 보여 준다', async () => {
    const state = list({ hasMore: true })
    const wrapper = mountState(state)

    expect(wrapper.text()).not.toContain('비어 있어요')
    const more = wrapper.findAll('button').find((b) => b.text() === '더 보기')
    expect(more).toBeTruthy()
    await more.trigger('click')
    expect(state.loadMore).toHaveBeenCalled()
  })

  it('더 받을 페이지가 없으면 빈 안내를 보여 준다', () => {
    const wrapper = mountState(list())
    expect(wrapper.text()).toContain('비어 있어요')
  })
})
