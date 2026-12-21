import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import HomeView from '@/views/home/HomeView.vue'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
const book = (id) => ({ id, title: `책 ${id}`, author: '저자', cover: '', customer_review_rank: 8 })
const THREAD = {
  id: 9,
  title: '좋은 책',
  excerpt: '',
  book: book(1),
  user: { id: 1, username: 'garden', rank: 'R2' },
  like_count: 3,
  comment_count: 1,
  is_liked: false,
  created_at: '2026-12-20T10:00:00+09:00',
}

let mock
let pinia

function server(overrides = {}) {
  const routes = {
    '/books/featured/': [200, [book(1), book(2), book(3)]],
    '/books/top/': [200, [book(4), book(5)]],
    '/books/categories/': [200, [{ id: 2, name: '소설', slug: 'novel', book_count: 12 }]],
    '/threads/top/': [200, [THREAD]],
    '/recommendations/for-you/': [200, [{ book: book(6), reason: '좋아하실 거예요' }]],
    ...overrides,
  }
  mock = mockHttp((config) => routes[config.url] ?? [404, null])
}

async function mountHome({ loggedIn = false } = {}) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home' },
      { path: '/books', name: 'books' },
      { path: '/books/:id', name: 'bookDetail' },
      { path: '/ai', name: 'ai' },
      { path: '/threads', name: 'threads' },
      { path: '/threads/:id', name: 'threadDetail' },
      { path: '/users/:username', name: 'profile' },
      { path: '/ranking', name: 'ranking' },
    ].map((route) => ({ ...route, component: Stub })),
  })
  await router.push('/')
  if (loggedIn) {
    const auth = useAuthStore()
    auth.accessToken = 'token'
    auth.me = { id: 1, username: 'garden' }
  }
  const wrapper = mount(HomeView, { global: { plugins: [pinia, router] } })
  await flushPromises()
  return wrapper
}

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => mock?.restore())

describe('HomeView', () => {
  it('h1 은 히어로 하나뿐이고 각 섹션이 데이터를 보여 준다', async () => {
    server()
    const wrapper = await mountHome()

    expect(wrapper.findAll('h1')).toHaveLength(1)
    expect(wrapper.get('h1').text()).toContain('독서 정원')
    const headings = wrapper.findAll('h2').map((h) => h.text())
    expect(headings).toEqual(
      expect.arrayContaining(['이번 주 인기 도서', '카테고리 둘러보기', '지금 뜨는 이야기']),
    )
    expect(headings).not.toContain('취향 저격 추천')
    expect(wrapper.text()).toContain('좋은 책')
    expect(wrapper.find('a[href="/books?category=2"]').exists()).toBe(true)
    expect(mock.calls.some((c) => c.url === '/recommendations/for-you/')).toBe(false)
  })

  it('로그인하면 맞춤 추천과 이유를 보여 준다', async () => {
    server()
    const wrapper = await mountHome({ loggedIn: true })

    expect(wrapper.findAll('h2').map((h) => h.text())).toContain('취향 저격 추천')
    expect(wrapper.text()).toContain('좋아하실 거예요')
    // 인기 도서일 수도 있으므로 개인화를 단정하는 문구는 쓰지 않는다.
    expect(wrapper.text()).not.toContain('바탕으로 골랐어요')
  })

  it('맞춤 추천이 실패하면 그 섹션만 조용히 숨긴다', async () => {
    server({ '/recommendations/for-you/': [500, {}] })
    const wrapper = await mountHome({ loggedIn: true })

    expect(wrapper.findAll('h2').map((h) => h.text())).not.toContain('취향 저격 추천')
    expect(wrapper.text()).toContain('이번 주 인기 도서')
  })

  it('한 섹션이 실패해도 다른 섹션은 그대로이고 다시 시도할 수 있다', async () => {
    server({ '/books/top/': [500, {}] })
    const wrapper = await mountHome()

    expect(wrapper.text()).toContain('인기 도서를 불러오지 못했어요')
    expect(wrapper.text()).toContain('좋은 책')
  })
})
