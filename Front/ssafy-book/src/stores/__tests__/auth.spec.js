import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/stores/auth'
import { authHeader, mockHttp } from '@/test/mockAdapter'

const ME = { id: 1, username: 'garden', email: 'g@example.com', is_staff: false, rank: 'R2' }

let mock

beforeEach(() => {
  setActivePinia(createPinia())
})

afterEach(() => {
  mock?.restore()
})

describe('auth.bootstrap', () => {
  it('refresh 쿠키가 유효하면 토큰을 메모리에 두고 /users/me/ 를 불러온다', async () => {
    mock = mockHttp((config) => {
      if (config.url === '/auth/token/refresh/') return [200, { access: 'access-1' }]
      if (config.url === '/users/me/') return [200, ME]
      return [404, null]
    })
    const auth = useAuthStore()

    await expect(auth.bootstrap()).resolves.toBe(true)

    expect(auth.accessToken).toBe('access-1')
    expect(auth.me).toEqual(ME)
    expect(auth.isLoggedIn).toBe(true)
    expect(auth.isStaff).toBe(false)
    expect(auth.ready).toBe(true)
    expect(authHeader(mock.calls[1])).toBe('Bearer access-1')
  })

  it('여러 번 불려도 refresh 는 한 번만 한다', async () => {
    mock = mockHttp((config) =>
      config.url === '/auth/token/refresh/' ? [200, { access: 'a' }] : [200, ME],
    )
    const auth = useAuthStore()

    await Promise.all([auth.bootstrap(), auth.bootstrap()])
    await auth.bootstrap()

    expect(mock.calls.filter((c) => c.url === '/auth/token/refresh/')).toHaveLength(1)
  })

  it('refresh 가 실패하면 reject 하지 않고 비로그인 상태로 둔다', async () => {
    mock = mockHttp(() => [401, { code: 'not_authenticated', message: '로그인이 필요합니다.' }])
    const auth = useAuthStore()

    await expect(auth.bootstrap()).resolves.toBe(false)

    expect(auth.isLoggedIn).toBe(false)
    expect(auth.accessToken).toBeNull()
    expect(auth.me).toBeNull()
    expect(auth.ready).toBe(true)
    expect(mock.calls).toHaveLength(1)
  })

  it('refresh 는 됐지만 /users/me/ 가 실패하면 세션을 비운다', async () => {
    mock = mockHttp((config) =>
      config.url === '/auth/token/refresh/' ? [200, { access: 'a' }] : [500, null],
    )
    const auth = useAuthStore()

    await expect(auth.bootstrap()).resolves.toBe(false)
    expect(auth.accessToken).toBeNull()
  })
})

describe('auth login/logout', () => {
  it('login 은 access 와 Me 를 저장하고 user 를 돌려준다', async () => {
    mock = mockHttp(() => [200, { access: 'tok', user: ME }])
    const auth = useAuthStore()

    await expect(auth.login({ username: 'garden', password: 'pw' })).resolves.toEqual(ME)
    expect(auth.isLoggedIn).toBe(true)
    expect(authHeader(mock.calls[0])).toBeFalsy()
  })

  it('login 실패는 ApiError 로 reject 하고 상태를 바꾸지 않는다', async () => {
    mock = mockHttp(() => [
      401,
      { code: 'invalid_credentials', message: '아이디 또는 비밀번호가 올바르지 않습니다.' },
    ])
    const auth = useAuthStore()

    await expect(auth.login({ username: 'x', password: 'y' })).rejects.toMatchObject({
      code: 'invalid_credentials',
    })
    expect(auth.isLoggedIn).toBe(false)
  })

  it('logout 은 서버 요청이 실패해도 로컬 세션을 비운다', async () => {
    mock = mockHttp((config) =>
      config.url === '/auth/logout/' ? 'network' : [200, { access: 'tok', user: ME }],
    )
    const auth = useAuthStore()
    await auth.login({ username: 'garden', password: 'pw' })

    await auth.logout()

    expect(auth.isLoggedIn).toBe(false)
    expect(auth.accessToken).toBeNull()
  })

  it('refresh 실패로 세션이 만료되면 상태를 비우고 리스너에 알린다', async () => {
    mock = mockHttp((config) => {
      if (config.url === '/auth/login/') return [200, { access: 'old', user: ME }]
      return [401, { code: 'not_authenticated', message: '로그인이 필요합니다.' }]
    })
    const auth = useAuthStore()
    const listener = vi.fn()
    auth.onSessionExpired(listener)
    await auth.login({ username: 'garden', password: 'pw' })

    await expect(auth.refreshMe()).rejects.toMatchObject({ status: 401 })

    expect(auth.isLoggedIn).toBe(false)
    expect(listener).toHaveBeenCalledWith({ wasLoggedIn: true })
  })
})
