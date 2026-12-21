import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { listThreads } from '@/api/threads'
import { buildFeedParams, resolveFeedTab } from '@/components/thread/threadFeed'
import { useAuthStore } from '@/stores/auth'
import ThreadFeedView from '@/views/threads/ThreadFeedView.vue'

vi.mock('@/api/threads', () => ({ listThreads: vi.fn() }))

describe('threadFeed rules', () => {
  it('탭·검색어를 GET /threads/ 쿼리로 바꾼다', () => {
    expect(buildFeedParams('latest')).toEqual({ ordering: '-created_at' })
    expect(buildFeedParams('popular', '봄')).toEqual({ search: '봄', ordering: '-like_count' })
    expect(buildFeedParams('following')).toEqual({ feed: 'following' })
  })

  it('모르는 탭은 최신으로', () => {
    expect(resolveFeedTab('popular')).toBe('popular')
    expect(resolveFeedTab('nope')).toBe('latest')
    expect(resolveFeedTab(undefined)).toBe('latest')
  })
})

describe('ThreadFeedView', () => {
  const Stub = { template: '<div />' }
  let pinia

  beforeEach(() => {
    pinia = createPinia()
    setActivePinia(pinia)
    vi.mocked(listThreads).mockReset()
    vi.mocked(listThreads).mockResolvedValue({ count: 0, next: null, results: [] })
  })

  async function mountAt(path) {
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [
        { path: '/threads', name: 'threads', component: ThreadFeedView },
        ...['signin', 'signup', 'books', 'home'].map((name) => ({
          path: `/${name}`,
          name,
          component: Stub,
        })),
      ],
    })
    router.push(path)
    await router.isReady()
    const wrapper = mount(ThreadFeedView, { global: { plugins: [pinia, router] } })
    await flushPromises()
    return wrapper
  }

  it('로그아웃 상태의 팔로잉 탭은 API 를 부르지 않고 로그인 안내를 보여 준다', async () => {
    const wrapper = await mountAt('/threads?tab=following')
    expect(listThreads).not.toHaveBeenCalled()
    expect(wrapper.text()).toContain('로그인하고 팔로잉 피드를 만나 보세요')
    wrapper.unmount()
  })

  it('로그인 상태의 팔로잉 탭은 feed=following 으로 요청한다', async () => {
    const auth = useAuthStore()
    auth.accessToken = 'token'
    auth.me = { id: 1, username: 'me' }
    const wrapper = await mountAt('/threads?tab=following&search=봄')
    expect(listThreads).toHaveBeenCalledWith(
      expect.objectContaining({ feed: 'following', search: '봄', page: 1 }),
      expect.anything(),
    )
    wrapper.unmount()
  })
})
