import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { h } from 'vue'
import { RouterView, createMemoryHistory, createRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { authHeader, mockHttp } from '@/test/mockAdapter'
import ThreadDetailView from '@/views/threads/ThreadDetailView.vue'

const Stub = { render: () => h('div') }

const THREAD = {
  id: 7,
  title: '데미안을 읽고',
  book: { id: 3, title: '데미안', author: '헤세', cover: '' },
  user: { id: 1, username: 'writer', rank: 'R2' },
  read_date: null,
  like_count: 2,
  comment_count: 0,
  content: '본문',
  my_rating: null,
  created_at: '2026-12-20T10:00:00+09:00',
  updated_at: '2026-12-20T10:00:00+09:00',
}

let mock
let wrapper
let pinia

/** 보는 사람(Authorization)에 따라 is_liked·is_owner 가 달라지는 서버 */
function server({ hidden = false } = {}) {
  mock = mockHttp((config) => {
    const viewer = authHeader(config)
    if (config.url === '/threads/7/') {
      return [
        200,
        {
          ...THREAD,
          is_liked: viewer === 'Bearer me',
          is_owner: false,
          ...(viewer === 'Bearer staff' ? { is_hidden: hidden } : {}),
        },
      ]
    }
    if (config.url === '/threads/7/comments/') {
      return [200, { count: 0, next: null, previous: null, results: [] }]
    }
    if (config.url === '/moderation/thread/7/unhide/') {
      return [200, { target_type: 'thread', id: 7, is_hidden: false }]
    }
    return [404, { code: 'not_found', message: '없음' }]
  })
}

async function mountAt(path) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      {
        path: '/threads/:id',
        name: 'threadDetail',
        component: ThreadDetailView,
        props: (r) => ({ id: Number(r.params.id) }),
      },
      { path: '/threads', name: 'threads', component: Stub },
      { path: '/threads/:id/edit', name: 'threadEdit', component: Stub },
      { path: '/', name: 'home', component: Stub },
      { path: '/books/:id', name: 'bookDetail', component: Stub },
      { path: '/users/:username', name: 'profile', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
    ],
  })
  await router.push(path)
  wrapper = mount({ render: () => h(RouterView) }, { global: { plugins: [pinia, router] } })
  await flushPromises()
  return router
}

const likeButton = () => wrapper.find('[aria-pressed]')
const buttonByText = (text) => wrapper.findAll('button').find((b) => b.text().includes(text))

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => {
  wrapper?.unmount()
  mock?.restore()
})

describe('ThreadDetailView', () => {
  it('로그인하면 보는 사람 기준 값(is_liked)과 댓글을 다시 불러온다', async () => {
    server()
    await mountAt('/threads/7')
    expect(likeButton().attributes('aria-pressed')).toBe('false')
    const before = mock.calls.length

    const auth = useAuthStore()
    auth.accessToken = 'me'
    auth.me = { id: 5, username: 'me' }
    await flushPromises()

    const after = mock.calls.slice(before).map((c) => c.url)
    expect(after).toContain('/threads/7/')
    expect(after).toContain('/threads/7/comments/')
    expect(likeButton().attributes('aria-pressed')).toBe('true')

    // 로그아웃해도 다시 불러와 이전 사용자의 상태가 남지 않는다.
    auth.reset()
    await flushPromises()
    expect(likeButton().attributes('aria-pressed')).toBe('false')
  })

  it('staff 는 숨김 글에서 숨김 배지와 숨김 해제 버튼을 보고, 해제할 수 있다', async () => {
    server({ hidden: true })
    const auth = useAuthStore()
    auth.accessToken = 'staff'
    auth.me = { id: 9, username: 'admin', is_staff: true }
    await mountAt('/threads/7')

    expect(wrapper.text()).toContain('숨김')
    await buttonByText('숨김 해제').trigger('click')
    await flushPromises()
    useUiStore().resolveConfirm(true)
    await flushPromises()

    expect(mock.calls.some((c) => c.url === '/moderation/thread/7/unhide/')).toBe(true)
    expect(buttonByText('숨김 해제')).toBeUndefined()
  })

  it('숨김이 아니거나 staff 가 아니면 숨김 해제 버튼이 없다', async () => {
    server({ hidden: false })
    const auth = useAuthStore()
    auth.accessToken = 'staff'
    auth.me = { id: 9, username: 'admin', is_staff: true }
    await mountAt('/threads/7')

    expect(buttonByText('숨김 해제')).toBeUndefined()
  })
})
