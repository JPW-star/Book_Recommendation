import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter, RouterView } from 'vue-router'

import { SEARCH_DEBOUNCE_MS } from '@/components/books/browseQuery'
import BookBrowseView from '@/views/books/BookBrowseView.vue'
import { mockHttp, tick } from '@/test/mockAdapter'

const Stub = { render: () => null }
const CATEGORIES = [
  { id: 2, name: '소설', slug: 'novel', book_count: 120 },
  { id: 5, name: '과학', slug: 'science', book_count: 40 },
]
const BOOK = {
  id: 1,
  title: '토지',
  author: '박경리',
  cover: '',
  category: { id: 2, name: '소설' },
}

let mock
let pinia

function server({ results = [BOOK] } = {}) {
  mock = mockHttp((config) => {
    if (config.url === '/books/categories/') return [200, CATEGORIES]
    if (config.url === '/books/') {
      return [200, { count: results.length, next: null, previous: null, results }]
    }
    return [404, null]
  })
}

const bookRequests = () => mock.calls.filter((c) => c.url === '/books/')

async function mountAt(path) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'home', component: Stub },
      { path: '/books', name: 'books', component: BookBrowseView },
      { path: '/books/:id', name: 'bookDetail', component: Stub },
    ],
  })
  await router.push(path)
  const wrapper = mount(RouterView, { global: { plugins: [pinia, router] } })
  await flushPromises()
  return { wrapper, router }
}

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => mock?.restore())

describe('BookBrowseView — URL 쿼리 동기화', () => {
  it('URL 쿼리로 검색어·카테고리·정렬·제목·요청 파라미터를 정한다', async () => {
    server()
    const { wrapper } = await mountAt('/books?q=토지&category=2&ordering=-rating')

    expect(wrapper.get('input[type="search"]').element.value).toBe('토지')
    expect(wrapper.get('select').element.value).toBe('-rating')
    expect(wrapper.get('h1').text()).toBe('소설 · ‘토지’ 검색 결과')
    expect(document.title).toContain('소설 · ‘토지’ 검색 결과')
    expect(bookRequests()[0].params).toMatchObject({
      search: '토지',
      category: 2,
      ordering: '-rating',
      page: 1,
    })
    const pressed = wrapper.findAll('[aria-pressed="true"]').map((b) => b.text())
    expect(pressed).toEqual([expect.stringContaining('소설')])
    expect(wrapper.text()).toContain('총 1권')
  })

  it('입력은 잠시 기다렸다가 router.replace 로 반영한다', async () => {
    server()
    const { wrapper, router } = await mountAt('/books')
    const replace = vi.spyOn(router, 'replace')
    const push = vi.spyOn(router, 'push')

    await wrapper.get('input[type="search"]').setValue('데미안')
    await tick(SEARCH_DEBOUNCE_MS / 2)
    expect(router.currentRoute.value.query.q).toBeUndefined()

    await tick(SEARCH_DEBOUNCE_MS)
    await flushPromises()

    expect(replace).toHaveBeenCalledWith({ name: 'books', query: { q: '데미안' } })
    expect(push).not.toHaveBeenCalled()
    expect(router.currentRoute.value.query).toEqual({ q: '데미안' })
    expect(bookRequests().at(-1).params.search).toBe('데미안')
  })

  it('카테고리 칩은 router.push(입력 중인 검색어 포함), 뒤로 가기하면 이전 상태로 돌아간다', async () => {
    server()
    const { wrapper, router } = await mountAt('/books?q=토지')

    const chip = wrapper.findAll('button').find((b) => b.text().startsWith('과학'))
    await chip.trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.query).toEqual({ q: '토지', category: '5' })
    expect(bookRequests().at(-1).params).toMatchObject({ search: '토지', category: 5 })

    await wrapper.get('select').setValue('title')
    await flushPromises()
    expect(router.currentRoute.value.query).toEqual({ q: '토지', category: '5', ordering: 'title' })

    router.back()
    await flushPromises()
    expect(router.currentRoute.value.query).toEqual({ q: '토지', category: '5' })
    expect(wrapper.get('select').element.value).toBe('-popularity')
  })

  it('뒤로 가기로 검색어가 바뀌면 입력창도 따라간다', async () => {
    server()
    const { wrapper, router } = await mountAt('/books?q=토지')
    await router.push({ name: 'books', query: { q: '코스모스' } })
    await flushPromises()
    expect(wrapper.get('input[type="search"]').element.value).toBe('코스모스')

    router.back()
    await flushPromises()
    expect(wrapper.get('input[type="search"]').element.value).toBe('토지')
  })

  it('결과가 없으면 빈 상태와 필터 초기화 버튼을 보여 준다', async () => {
    server({ results: [] })
    const { wrapper, router } = await mountAt('/books?q=없는책&category=5')

    expect(wrapper.text()).toContain('조건에 맞는 책이 없어요')
    const reset = wrapper.findAll('button').find((b) => b.text() === '필터 초기화')
    await reset.trigger('click')
    await flushPromises()

    expect(router.currentRoute.value.query).toEqual({})
    expect(wrapper.get('input[type="search"]').element.value).toBe('')
  })

  it('불러오기에 실패하면 에러와 다시 시도 버튼을 보여 준다', async () => {
    mock = mockHttp((config) =>
      config.url === '/books/categories/' ? [200, CATEGORIES] : [500, { message: '서버 오류' }],
    )
    const { wrapper } = await mountAt('/books')

    expect(wrapper.get('[role="alert"]').text()).toContain('도서를 불러오지 못했어요')
    expect(wrapper.findAll('button').some((b) => b.text() === '다시 시도')).toBe(true)
  })
})
