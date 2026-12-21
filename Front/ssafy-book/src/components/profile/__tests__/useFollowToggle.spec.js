import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useFollowToggle } from '@/components/profile/useFollowToggle'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { mockHttp } from '@/test/mockAdapter'

let mock

/** 응답을 직접 풀어 주는 지연 핸들러 */
function deferredHandler() {
  const pending = []
  const handler = (config) =>
    new Promise((resolve) => {
      pending.push({ config, resolve })
    })
  return { handler, pending }
}

/** 화면 상태 흉내: apply 가 호출될 때마다 기록 */
function makeTarget(initial) {
  const state = { ...initial }
  const history = []
  const apply = vi.fn((next) => {
    state.following = next.following
    state.followersCount = next.followersCount
    history.push({ ...next })
  })
  return { state, history, apply }
}

beforeEach(() => {
  setActivePinia(createPinia())
  const auth = useAuthStore()
  auth.setMe({ id: 1, username: 'me', followings_count: 3 })
})

afterEach(() => {
  mock?.restore()
  vi.useRealTimers()
})

describe('useFollowToggle', () => {
  it('누르는 즉시 낙관적으로 뒤집고, 서버 응답 값으로 확정한다', async () => {
    const { handler, pending } = deferredHandler()
    mock = mockHttp(handler)
    const auth = useAuthStore()
    const { toggle, isPending } = useFollowToggle({ requireAuth: () => true })
    const target = makeTarget({ following: false, followersCount: 10 })

    const done = toggle({ username: 'bob', ...target.state, apply: target.apply })

    // 낙관적 상태
    expect(target.state).toEqual({ following: true, followersCount: 11 })
    expect(auth.me.followings_count).toBe(4)
    expect(isPending('bob')).toBe(true)

    await vi.waitFor(() => expect(pending).toHaveLength(1))
    expect(pending[0].config.method).toBe('post')
    expect(pending[0].config.url).toBe('/users/bob/follow/')
    pending[0].resolve([200, { following: true, followers_count: 15 }])

    await expect(done).resolves.toBe(true)
    expect(target.state).toEqual({ following: true, followersCount: 15 })
    expect(auth.me.followings_count).toBe(4)
    expect(isPending('bob')).toBe(false)
  })

  it('언팔로우는 DELETE 를 보내고 팔로워 수를 줄인다', async () => {
    mock = mockHttp(() => [200, { following: false, followers_count: 9 }])
    const auth = useAuthStore()
    const { toggle } = useFollowToggle({ requireAuth: () => true })
    const target = makeTarget({ following: true, followersCount: 10 })

    await toggle({ username: 'bob', ...target.state, apply: target.apply })

    expect(mock.calls[0].method).toBe('delete')
    expect(target.history[0]).toEqual({ following: false, followersCount: 9 })
    expect(target.state).toEqual({ following: false, followersCount: 9 })
    expect(auth.me.followings_count).toBe(2)
  })

  it('실패하면 이전 상태로 되돌리고 내 팔로잉 수도 복구하며 토스트를 띄운다', async () => {
    mock = mockHttp(() => [500, { code: 'server_error', message: '서버 오류' }])
    const auth = useAuthStore()
    const ui = useUiStore()
    const { toggle, isPending } = useFollowToggle({ requireAuth: () => true })
    const target = makeTarget({ following: false, followersCount: 10 })

    await expect(toggle({ username: 'bob', ...target.state, apply: target.apply })).resolves.toBe(
      false,
    )

    expect(target.history).toEqual([
      { following: true, followersCount: 11 },
      { following: false, followersCount: 10 },
    ])
    expect(auth.me.followings_count).toBe(3)
    expect(isPending('bob')).toBe(false)
    expect(ui.toasts).toHaveLength(1)
    expect(ui.toasts[0]).toMatchObject({ type: 'error', message: '서버 오류' })
  })

  it('요청이 끝나기 전 다시 누르면 무시한다(연타 방지)', async () => {
    const { handler, pending } = deferredHandler()
    mock = mockHttp(handler)
    const { toggle } = useFollowToggle({ requireAuth: () => true })
    const target = makeTarget({ following: false, followersCount: 1 })

    const first = toggle({ username: 'bob', ...target.state, apply: target.apply })
    const second = await toggle({ username: 'bob', ...target.state, apply: target.apply })

    expect(second).toBe(false)
    await vi.waitFor(() => expect(pending).toHaveLength(1))
    pending[0].resolve([200, { following: true, followers_count: 2 }])
    await first
    expect(mock.calls).toHaveLength(1)
    expect(target.apply).toHaveBeenCalledTimes(2)
  })

  it('로그인하지 않았으면 아무것도 하지 않는다', async () => {
    mock = mockHttp(() => [200, {}])
    const requireAuth = vi.fn(() => false)
    const { toggle } = useFollowToggle({ requireAuth })
    const target = makeTarget({ following: false, followersCount: 1 })

    await expect(toggle({ username: 'bob', ...target.state, apply: target.apply })).resolves.toBe(
      false,
    )
    expect(requireAuth).toHaveBeenCalled()
    expect(target.apply).not.toHaveBeenCalled()
    expect(mock.calls).toHaveLength(0)
  })

  it('자기 자신은 팔로우하지 않는다', async () => {
    mock = mockHttp(() => [200, {}])
    const { toggle } = useFollowToggle({ requireAuth: () => true })
    const target = makeTarget({ following: false, followersCount: 0 })

    await expect(toggle({ username: 'me', ...target.state, apply: target.apply })).resolves.toBe(
      false,
    )
    expect(mock.calls).toHaveLength(0)
  })

  it('팔로워 수를 모르는 목록 항목(null)은 수를 건드리지 않는다', async () => {
    mock = mockHttp(() => [200, { following: true }])
    const { toggle } = useFollowToggle({ requireAuth: () => true })
    const target = makeTarget({ following: false, followersCount: null })

    await toggle({ username: 'bob', ...target.state, apply: target.apply })
    expect(target.history).toEqual([
      { following: true, followersCount: null },
      { following: true, followersCount: null },
    ])
  })
})
