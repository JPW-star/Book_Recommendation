import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import BookDetailView from '@/views/books/BookDetailView.vue'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }

const detail = (id, extra = {}) => ({
  id,
  title: `책 ${id}`,
  subtitle: '',
  author: '저자',
  publisher: '출판사',
  cover: '',
  pubdate: '2020-01-02',
  isbn13: `978000000000${id}`,
  description: '소개',
  category: { id: 3, name: '소설' },
  customer_review_rank: 8,
  rating_avg: 4,
  rating_count: 2,
  rating_distribution: { 1: 0, 2: 0, 3: 0, 4: 2, 5: 0 },
  threads_count: 0,
  shelf_count: 5,
  my_shelf: null,
  ...extra,
})

let mock
let pinia

function server(handler) {
  mock = mockHttp((config) => {
    const custom = handler?.(config)
    if (custom) return custom
    const match = /^\/books\/(\d+)\/$/.exec(config.url)
    if (match) return [200, detail(Number(match[1]))]
    if (/^\/books\/\d+\/similar\/$/.test(config.url)) return [200, []]
    if (config.url === '/threads/')
      return [200, { count: 0, next: null, previous: null, results: [] }]
    return [404, null]
  })
}

async function mountDetail(id) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/books', name: 'books', component: Stub },
      { path: '/books/:id', name: 'bookDetail', component: Stub },
      { path: '/books/:id/threads/new', name: 'threadCreate', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
    ],
  })
  await router.push(`/books/${id}`)
  const wrapper = mount(BookDetailView, {
    props: { id },
    global: { plugins: [pinia, router] },
  })
  await flushPromises()
  return wrapper
}

const urls = () =>
  mock.calls.map((c) => `${c.url}${c.params?.book ? `?book=${c.params.book}` : ''}`)

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => mock?.restore())

describe('BookDetailView', () => {
  it('도서·비슷한 책·이 책의 이야기를 불러온다', async () => {
    server()
    const wrapper = await mountDetail(1)

    expect(wrapper.get('h1').text()).toBe('책 1')
    expect(urls()).toEqual(
      expect.arrayContaining(['/books/1/', '/books/1/similar/', '/threads/?book=1']),
    )
    expect(wrapper.text()).toContain('5명의 서재에 담김')
  })

  it('id 가 바뀌면(비슷한 책으로 이동) 모든 섹션을 다시 불러온다', async () => {
    server()
    const wrapper = await mountDetail(1)
    mock.calls.length = 0

    await wrapper.setProps({ id: 2 })
    await flushPromises()

    expect(wrapper.get('h1').text()).toBe('책 2')
    expect(urls()).toEqual(
      expect.arrayContaining(['/books/2/', '/books/2/similar/', '/threads/?book=2']),
    )
  })

  it('API 404 면 책을 찾을 수 없다는 화면을 보여 준다', async () => {
    server((config) => (config.url === '/books/99/' ? [404, { code: 'not_found' }] : null))
    const wrapper = await mountDetail(99)

    expect(wrapper.get('h1').text()).toBe('책을 찾을 수 없어요')
    expect(wrapper.text()).not.toContain('비슷한 책')
  })

  it('그 밖의 오류는 다시 시도할 수 있다', async () => {
    let fail = true
    server((config) => (config.url === '/books/1/' && fail ? [500, {}] : null))
    const wrapper = await mountDetail(1)

    expect(wrapper.get('h1').text()).toBe('도서 정보를 불러오지 못했어요')
    fail = false
    await wrapper
      .findAll('button')
      .find((b) => b.text() === '다시 시도')
      .trigger('click')
    await flushPromises()

    expect(wrapper.get('h1').text()).toBe('책 1')
  })
})
