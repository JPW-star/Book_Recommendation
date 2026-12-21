import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { h } from 'vue'
import { RouterView, createMemoryHistory, createRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import ProfileView from '@/views/profile/ProfileView.vue'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => h('div') }

const user = (username, extra = {}) => ({
  id: username.length,
  username,
  bio: `${username} 소개`,
  rank: 'R2',
  reputation: 125,
  date_joined: '2025-03-01T00:00:00+09:00',
  followers_count: 2,
  followings_count: 1,
  threads_count: 1,
  read_count: 3,
  is_following: false,
  badges: [
    {
      code: 'FIRST_THREAD',
      name: '첫 기록',
      description: '',
      icon: '✍️',
      acquired_at: '2025-03-02',
    },
    { code: 'READ_10', name: '열 권의 여정', description: '', icon: '📚', acquired_at: null },
  ],
  ...extra,
})

const page = (results) => ({ count: results.length, next: null, previous: null, results })
const thread = {
  id: 7,
  title: '앨리스의 첫 기록',
  excerpt: '좋았다',
  book: { id: 3, title: '데미안', author: '헤세', cover: '' },
  user: { id: 5, username: 'alice', rank: 'R2' },
  like_count: 0,
  comment_count: 0,
  is_liked: false,
  created_at: '2025-03-02T10:00:00+09:00',
}

let mock
let wrapper

function makeRouter() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/users/:username', name: 'profile', component: ProfileView, props: true },
      { path: '/', name: 'home', component: Stub },
      { path: '/books', name: 'books', component: Stub },
      { path: '/books/:id', name: 'bookDetail', component: Stub },
      { path: '/threads/:id', name: 'threadDetail', component: Stub },
      { path: '/settings', name: 'settings', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
    ],
  })
}

async function mountAt(path) {
  const router = makeRouter()
  await router.push(path)
  wrapper = mount(
    { render: () => h(RouterView) },
    {
      global: { plugins: [router] },
      attachTo: document.body,
    },
  )
  await flushPromises()
  return router
}

beforeEach(() => {
  setActivePinia(createPinia())
  mock = mockHttp((config) => {
    const routes = {
      '/users/alice/': [
        200,
        user('alice', { is_following: config.headers?.get?.('Authorization') === 'Bearer t' }),
      ],
      '/users/Alice/': [200, user('alice')],
      '/users/Alice/threads/': [200, page([thread])],
      '/users/bob/': [200, user('bob', { threads_count: 0, badges: [] })],
      '/users/alice/threads/': [200, page([thread])],
      '/users/bob/threads/': [200, page([])],
    }
    return routes[config.url] ?? [404, { code: 'not_found', message: '없음' }]
  })
})

afterEach(() => {
  wrapper?.unmount()
  mock?.restore()
  document.body.innerHTML = ''
})

describe('ProfileView', () => {
  it('헤더와 기록 탭을 그린다', async () => {
    await mountAt('/users/alice')

    expect(wrapper.get('h1').text()).toBe('alice')
    expect(wrapper.text()).toContain("다음 랭크 '잎새'까지 75점")
    expect(wrapper.get('[role="progressbar"]').attributes('aria-valuenow')).toBe('50')
    expect(wrapper.text()).toContain('앨리스의 첫 기록')
  })

  it('같은 화면에서 다른 사용자로 이동하면 프로필과 목록을 새로 불러온다', async () => {
    const router = await mountAt('/users/alice')
    expect(wrapper.text()).toContain('앨리스의 첫 기록')

    await router.push('/users/bob')
    await flushPromises()

    expect(wrapper.get('h1').text()).toBe('bob')
    expect(wrapper.text()).not.toContain('앨리스의 첫 기록')
    expect(wrapper.text()).toContain('아직 공개된 기록이 없어요')
    expect(mock.calls.map((c) => c.url)).toContain('/users/bob/threads/')
  })

  it('탭을 바꾸면 ?tab= 에 반영하고, 쿼리로 들어오면 그 탭을 연다', async () => {
    const router = await mountAt('/users/alice')

    await wrapper.get('#profile-tabs-tab-badges').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.query.tab).toBe('badges')
    expect(wrapper.get('#profile-tabs-panel-badges').text()).toContain('2개 중 1개')

    wrapper.unmount()
    await mountAt('/users/alice?tab=badges')
    expect(wrapper.get('#profile-tabs-tab-badges').attributes('aria-selected')).toBe('true')
  })

  it('없는 사용자면 안내를 보여 준다', async () => {
    await mountAt('/users/nobody')
    expect(wrapper.text()).toContain('사용자를 찾을 수 없어요')
  })

  it('URL 의 대소문자가 달라도 내 프로필이면 설정 버튼을 보여 준다(id 비교)', async () => {
    const auth = useAuthStore()
    auth.accessToken = 't'
    auth.me = { id: 5, username: 'alice' }
    await mountAt('/users/Alice')

    expect(wrapper.find('a[href="/settings"]').exists()).toBe(true)
    expect(wrapper.find('[aria-pressed]').exists()).toBe(false)
  })

  it('로그인 상태가 바뀌면 보는 사람 기준 값(is_following)을 다시 불러온다', async () => {
    await mountAt('/users/alice')
    expect(mock.calls.filter((c) => c.url === '/users/alice/')).toHaveLength(1)

    const auth = useAuthStore()
    auth.accessToken = 't'
    auth.me = { id: 99, username: 'viewer' }
    await flushPromises()

    expect(mock.calls.filter((c) => c.url === '/users/alice/')).toHaveLength(2)
    expect(wrapper.get('[aria-pressed]').attributes('aria-pressed')).toBe('true')
  })
})
