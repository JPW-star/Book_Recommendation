import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { routes } from '@/router'
import { useAuthStore } from '@/stores/auth'
import { mockHttp } from '@/test/mockAdapter'
import RankingView from '@/views/profile/RankingView.vue'

const Stub = { render: () => null }
const users = (from, n) =>
  Array.from({ length: n }, (_, i) => ({
    id: from + i,
    username: `user${from + i}`,
    rank: 'R2',
    reputation: 1000 - (from + i),
  }))

let mock
let pinia
let router
let wrapper

beforeEach(() => {
  vi.spyOn(window, 'scrollTo').mockImplementation(() => {})
  pinia = createPinia()
  setActivePinia(pinia)
  router = createRouter({
    history: createMemoryHistory(),
    routes: routes.map((r) => ({ ...r, component: Stub })),
  })
})

afterEach(() => {
  wrapper?.unmount()
  mock?.restore()
})

async function mountAt(path) {
  await router.push(path)
  wrapper = mount(RankingView, { global: { plugins: [pinia, router] } })
  await flushPromises()
  return wrapper
}

describe('RankingView', () => {
  it('1페이지는 1~3위를 시상대에, 4위부터 목록에 그리고 내 항목을 강조한다', async () => {
    useAuthStore().setMe({ id: 5, username: 'user5', rank: 'R2', reputation: 995 })
    mock = mockHttp(() => [
      200,
      { count: 25, next: '?page=2', previous: null, results: users(1, 20) },
    ])

    await mountAt('/ranking')

    expect(mock.calls[0].params).toMatchObject({ page: 1, page_size: 20 })
    expect(wrapper.findAll('.podium__item')).toHaveLength(3)
    const rows = wrapper.findAll('.ranking-list__row')
    expect(rows).toHaveLength(17)
    expect(rows[0].text()).toContain('4위')
    expect(wrapper.get('.ranking-list__row.is-me').text()).toContain('user5')
    expect(wrapper.find('nav[aria-label="랭킹 페이지"]').exists()).toBe(true)
  })

  it('?page=2 면 2페이지부터 불러오고 순위는 21위부터 이어진다', async () => {
    mock = mockHttp(() => [
      200,
      { count: 25, next: null, previous: '?page=1', results: users(21, 5) },
    ])

    await mountAt('/ranking?page=2')

    expect(mock.calls[0].params).toMatchObject({ page: 2 })
    expect(wrapper.find('.podium').exists()).toBe(false)
    expect(wrapper.findAll('.ranking-list__row')[0].text()).toContain('21위')
  })

  it('없는 페이지(404)면 첫 페이지로 돌아가는 버튼을 보여 준다', async () => {
    mock = mockHttp((config) =>
      config.params.page === 1
        ? [200, { count: 1, next: null, previous: null, results: users(1, 1) }]
        : [404, { code: 'not_found', message: '없음' }],
    )

    await mountAt('/ranking?page=9')
    const back = wrapper.findAll('button').find((b) => b.text().includes('첫 페이지로'))
    expect(back).toBeTruthy()

    await back.trigger('click')
    await flushPromises()

    expect(router.currentRoute.value.query.page).toBeUndefined()
    expect(wrapper.findAll('.podium__item')).toHaveLength(1)
  })
})
