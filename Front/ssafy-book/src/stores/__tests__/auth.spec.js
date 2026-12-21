import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/stores/auth'
import { authHeader, mockHttp } from '@/test/mockAdapter'

const ME = { id: 1, username: 'garden', email: 'g@example.com', is_staff: false, rank: 'R2' }

let mock
let pinia

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => {
  mock?.restore()
  // 스토어가 연 탭 간 채널을 닫는다(다음 테스트의 스토어에 메시지가 새지 않도록).
  pinia._s.forEach((store) => store.$dispose())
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
    expect(listener).toHaveBeenCalledWith({ wasLoggedIn: true, reason: 'expired' })
  })
})

describe('auth — 일시적인 실패는 세션을 끝내지 않는다', () => {
  it.each([429, 503])(
    'bootstrap 의 refresh 가 %i 이면 비로그인으로 두고 다시 시도하지 않는다',
    async (status) => {
      mock = mockHttp(() => [status, null])
      const auth = useAuthStore()

      await expect(auth.bootstrap()).resolves.toBe(false)
      await expect(auth.bootstrap()).resolves.toBe(false)

      expect(auth.isLoggedIn).toBe(false)
      expect(auth.ready).toBe(true)
      expect(mock.calls).toHaveLength(1)
    },
  )

  it('로그인 상태에서 refresh 가 503 이면 me·토큰을 유지하고 리스너를 부르지 않는다', async () => {
    mock = mockHttp((config) => {
      if (config.url === '/auth/login/') return [200, { access: 'old', user: ME }]
      if (config.url === '/auth/token/refresh/') return [503, null]
      return [401, { code: 'token_not_valid' }]
    })
    const auth = useAuthStore()
    const listener = vi.fn()
    auth.onSessionExpired(listener)
    await auth.login({ username: 'garden', password: 'pw' })

    await expect(auth.refreshMe()).rejects.toMatchObject({ status: 503 })

    expect(auth.isLoggedIn).toBe(true)
    expect(auth.accessToken).toBe('old')
    expect(auth.me).toEqual(ME)
    expect(listener).not.toHaveBeenCalled()
  })
})

describe('auth.refreshMe — 지난 세션을 되살리지 않는다', () => {
  function gatedMe() {
    let release
    const gate = new Promise((resolve) => (release = resolve))
    mock = mockHttp(async (config) => {
      if (config.url === '/auth/login/') return [200, { access: 'tok', user: ME }]
      if (config.url === '/auth/logout/') return [204, null]
      if (config.url === '/users/me/') {
        await gate
        return [200, { ...ME, reputation: 999 }]
      }
      return [404, null]
    })
    return () => release()
  }

  it('응답 전에 로그아웃하면 me 를 되살리지 않는다', async () => {
    const release = gatedMe()
    const auth = useAuthStore()
    await auth.login({ username: 'garden', password: 'pw' })

    const pending = auth.refreshMe()
    await auth.logout()
    release()

    await expect(pending).resolves.toBeNull()
    expect(auth.me).toBeNull()
    expect(auth.isLoggedIn).toBe(false)
  })

  it('응답 전에 다른 계정으로 바뀌면 새 계정의 me 를 덮지 않는다', async () => {
    const release = gatedMe()
    const auth = useAuthStore()
    await auth.login({ username: 'garden', password: 'pw' })

    const pending = auth.refreshMe()
    auth.reset()
    const other = { ...ME, id: 2, username: 'other' }
    mock.restore()
    mock = mockHttp(() => [200, { access: 'tok2', user: other }])
    await auth.login({ username: 'other', password: 'pw' })
    release()
    await pending

    expect(auth.me).toEqual(other)
  })
})

describe('탭 사이 로그아웃 (BroadcastChannel)', () => {
  /** 같은 이름의 다른 인스턴스에만 동기적으로 메시지를 보내는 가짜 BroadcastChannel */
  function fakeBroadcastChannel() {
    const instances = new Set()
    return class FakeChannel {
      constructor(name) {
        this.name = name
        this.listeners = new Set()
        instances.add(this)
      }
      addEventListener(type, fn) {
        if (type === 'message') this.listeners.add(fn)
      }
      removeEventListener(type, fn) {
        this.listeners.delete(fn)
      }
      postMessage(data) {
        instances.forEach((other) => {
          if (other !== this && other.name === this.name) {
            other.listeners.forEach((fn) => fn({ data }))
          }
        })
      }
      close() {
        instances.delete(this)
      }
    }
  }

  it('한 탭에서 로그아웃하면 다른 탭도 세션을 비우고 리스너에 logout 으로 알린다', async () => {
    vi.stubGlobal('BroadcastChannel', fakeBroadcastChannel())
    mock = mockHttp((config) =>
      config.url === '/auth/logout/' ? [204, null] : [200, { access: 'tok', user: ME }],
    )
    const tabA = useAuthStore()
    const piniaB = createPinia()
    const tabB = useAuthStore(piniaB)
    const listenerA = vi.fn()
    const listenerB = vi.fn()
    tabA.onSessionExpired(listenerA)
    tabB.onSessionExpired(listenerB)
    await tabA.login({ username: 'garden', password: 'pw' })
    await tabB.login({ username: 'garden', password: 'pw' })

    await tabA.logout()

    expect(tabB.isLoggedIn).toBe(false)
    expect(tabB.accessToken).toBeNull()
    expect(listenerB).toHaveBeenCalledWith({ wasLoggedIn: true, reason: 'logout' })
    // 로그아웃한 탭은 자기 메시지를 받지 않는다(화면 처리는 호출한 쪽이 한다).
    expect(listenerA).not.toHaveBeenCalled()
    piniaB._s.forEach((store) => store.$dispose())
  })

  it('다른 탭의 로그인은 전파하지 않는다', async () => {
    vi.stubGlobal('BroadcastChannel', fakeBroadcastChannel())
    mock = mockHttp(() => [200, { access: 'tok', user: ME }])
    const tabA = useAuthStore()
    const piniaB = createPinia()
    const tabB = useAuthStore(piniaB)

    await tabA.login({ username: 'garden', password: 'pw' })

    expect(tabB.isLoggedIn).toBe(false)
    piniaB._s.forEach((store) => store.$dispose())
  })

  it('BroadcastChannel 이 없어도 동작한다', async () => {
    vi.stubGlobal('BroadcastChannel', undefined)
    mock = mockHttp((config) =>
      config.url === '/auth/logout/' ? [204, null] : [200, { access: 'tok', user: ME }],
    )
    const auth = useAuthStore()
    await auth.login({ username: 'garden', password: 'pw' })
    await auth.logout()
    expect(auth.isLoggedIn).toBe(false)
  })
})
