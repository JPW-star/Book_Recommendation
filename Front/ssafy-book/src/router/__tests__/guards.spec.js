import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { installGuards, routes } from '@/router'
import { useAuthStore } from '@/stores/auth'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
let mock

function makeRouter() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: routes.map((r) => ({ ...r, component: Stub })),
  })
  installGuards(router)
  return router
}

function session(me) {
  mock = mockHttp((config) => {
    if (config.url === '/auth/token/refresh/') return me ? [200, { access: 'a' }] : [401, {}]
    if (config.url === '/users/me/') return [200, me]
    return [404, null]
  })
}

beforeEach(() => setActivePinia(createPinia()))
afterEach(() => mock?.restore())

describe('router guards', () => {
  it('requiresAuth: 비로그인이면 /signin?redirect= 로 보낸다', async () => {
    session(null)
    const router = makeRouter()
    await router.push('/ai?tab=history')
    expect(router.currentRoute.value.name).toBe('signin')
    expect(router.currentRoute.value.query.redirect).toBe('/ai?tab=history')
  })

  it('guestOnly: 로그인 상태면 redirect 쿼리(안전한 경로)로 보낸다', async () => {
    session({ username: 'g', is_staff: false })
    const router = makeRouter()
    await router.push('/signin?redirect=/books/3')
    expect(router.currentRoute.value.fullPath).toBe('/books/3')

    await router.push('/signup?redirect=//evil.com')
    expect(router.currentRoute.value.fullPath).toBe('/')
  })

  it('staffOnly: staff 가 아니면 같은 URL 에서 404 화면', async () => {
    session({ username: 'g', is_staff: false })
    const router = makeRouter()
    await router.push('/admin/reports')
    expect(router.currentRoute.value.name).toBe('notFound')
    expect(router.currentRoute.value.path).toBe('/admin/reports')
  })

  it('staff 는 관리자 화면에 들어간다', async () => {
    session({ username: 'admin', is_staff: true })
    const router = makeRouter()
    await router.push('/admin/reports')
    expect(router.currentRoute.value.name).toBe('adminReports')
  })

  it('bootstrap 은 여러 번 이동해도 한 번만 한다 + 문서 제목 갱신', async () => {
    session(null)
    const router = makeRouter()
    await router.push('/books')
    await router.push('/ranking')
    expect(mock.calls.filter((c) => c.url === '/auth/token/refresh/')).toHaveLength(1)
    expect(document.title).toBe('랭킹 · Book the Garden')
    expect(useAuthStore().ready).toBe(true)
  })

  it('숫자가 아닌 id 와 없는 경로는 404', async () => {
    session(null)
    const router = makeRouter()
    await router.push('/books/abc')
    expect(router.currentRoute.value.name).toBe('notFound')
    await router.push('/nope/deep')
    expect(router.currentRoute.value.name).toBe('notFound')
  })

  it('같은 경로에서 쿼리만 바뀌면 화면이 정한 동적 제목을 덮지 않는다', async () => {
    session(null)
    const router = makeRouter()
    await router.push('/books?category=1')
    // 화면(useDocumentTitle)이 데이터에 맞춰 바꾼 제목
    document.title = '소설 도서 · Book the Garden'

    await router.push('/books?category=1&ordering=-rating')
    expect(document.title).toBe('소설 도서 · Book the Garden')

    await router.push('/users/minji?tab=badges')
    expect(document.title).toBe('프로필 · Book the Garden')
    document.title = 'minji님의 정원 · Book the Garden'
    await router.push('/users/minji?tab=stats')
    expect(document.title).toBe('minji님의 정원 · Book the Garden')

    // 다른 경로로 가면 라우트 제목으로 바뀐다.
    await router.push('/users/seojun')
    expect(document.title).toBe('프로필 · Book the Garden')
  })

  it('첫 이동은 같은 경로여도 제목을 정한다', async () => {
    session(null)
    document.title = 'x'
    const router = makeRouter()
    await router.push('/')
    expect(document.title).toBe('Book the Garden')
  })
})
