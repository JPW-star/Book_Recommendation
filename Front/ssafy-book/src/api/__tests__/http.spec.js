import { afterEach, describe, expect, it, vi } from 'vitest'

import {
  ApiError,
  REFRESH_LOCK,
  api,
  configureHttpAuth,
  getFieldErrors,
  normalizeError,
  refreshAccessToken,
} from '@/api/http'
import { authHeader, mockHttp, tick } from '@/test/mockAdapter'

let mock

function useTokenBridge(initial) {
  const state = { token: initial }
  const onSessionExpired = vi.fn(() => {
    state.token = null
  })
  configureHttpAuth({
    getAccessToken: () => state.token,
    setAccessToken: (token) => {
      state.token = token
    },
    onSessionExpired,
  })
  return { state, onSessionExpired }
}

afterEach(() => {
  mock?.restore()
  configureHttpAuth({
    getAccessToken: () => null,
    setAccessToken: () => {},
    onSessionExpired: () => {},
  })
})

describe('http request interceptor', () => {
  it('메모리의 access 토큰을 Bearer 헤더로 붙인다', async () => {
    useTokenBridge('token-1')
    mock = mockHttp(() => [200, { ok: true }])

    await expect(api.get('/books/')).resolves.toEqual({ ok: true })
    expect(authHeader(mock.calls[0])).toBe('Bearer token-1')
    expect(mock.calls[0].baseURL).toBe('/api/v1')
    expect(mock.calls[0].withCredentials).toBe(true)
  })

  it('토큰이 없으면 Authorization 헤더를 붙이지 않는다', async () => {
    useTokenBridge(null)
    mock = mockHttp(() => [200, []])

    await api.get('/books/')
    expect(authHeader(mock.calls[0])).toBeFalsy()
  })
})

describe('http 401 handling', () => {
  it('동시에 401 을 받은 요청들은 refresh 를 한 번만 하고 모두 재시도한다', async () => {
    const { state } = useTokenBridge('old')
    let refreshCalls = 0
    mock = mockHttp(async (config) => {
      if (config.url === '/auth/token/refresh/') {
        refreshCalls += 1
        await tick(20)
        return [200, { access: 'new' }]
      }
      return authHeader(config) === 'Bearer new' ? [200, { url: config.url }] : [401, {}]
    })

    const results = await Promise.all([
      api.get('/users/me/'),
      api.get('/notifications/unread-count/'),
      api.get('/shelf/'),
    ])

    expect(refreshCalls).toBe(1)
    expect(state.token).toBe('new')
    expect(results.map((r) => r.url)).toEqual([
      '/users/me/',
      '/notifications/unread-count/',
      '/shelf/',
    ])
    // refresh 요청에는 (만료된) Bearer 를 붙이지 않는다.
    const refreshCall = mock.calls.find((c) => c.url === '/auth/token/refresh/')
    expect(authHeader(refreshCall)).toBeFalsy()
    // 원 요청 3 + refresh 1 + 재시도 3
    expect(mock.calls).toHaveLength(7)
  })

  it('refresh 가 실패하면 세션 만료 콜백을 부르고 ApiError(401)로 reject 한다', async () => {
    const { state, onSessionExpired } = useTokenBridge('old')
    mock = mockHttp((config) =>
      config.url === '/auth/token/refresh/'
        ? [401, { code: 'token_not_valid', message: '토큰이 유효하지 않습니다.', details: null }]
        : [401, { code: 'not_authenticated', message: '로그인이 필요합니다.', details: null }],
    )

    const error = await api.get('/users/me/').catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(401)
    expect(error.code).toBe('not_authenticated')
    expect(onSessionExpired).toHaveBeenCalledTimes(1)
    expect(state.token).toBeNull()
  })

  it('refresh 중 네트워크 오류면 세션을 유지하고 네트워크 에러를 돌려준다', async () => {
    const { state, onSessionExpired } = useTokenBridge('old')
    mock = mockHttp((config) => (config.url === '/auth/token/refresh/' ? 'network' : [401, {}]))

    const error = await api.get('/users/me/').catch((e) => e)

    expect(error.code).toBe('network_error')
    expect(onSessionExpired).not.toHaveBeenCalled()
    expect(state.token).toBe('old')
  })

  it('토큰 없이 보낸 요청의 401 은 refresh 하지 않는다', async () => {
    const { onSessionExpired } = useTokenBridge(null)
    mock = mockHttp(() => [401, { code: 'not_authenticated', message: '로그인이 필요합니다.' }])

    const error = await api.get('/notifications/').catch((e) => e)

    expect(error.status).toBe(401)
    expect(mock.calls).toHaveLength(1)
    expect(onSessionExpired).not.toHaveBeenCalled()
  })

  it('skipAuthRefresh 요청(로그인 등)의 401 은 그대로 돌려준다', async () => {
    useTokenBridge('old')
    mock = mockHttp(() => [
      401,
      { code: 'invalid_credentials', message: '아이디 또는 비밀번호가 올바르지 않습니다.' },
    ])

    const error = await api
      .post('/auth/login/', { username: 'a', password: 'b' }, { skipAuthRefresh: true })
      .catch((e) => e)

    expect(error.code).toBe('invalid_credentials')
    expect(mock.calls).toHaveLength(1)
  })
})

describe('normalizeError', () => {
  it('백엔드 에러 형태를 그대로 옮긴다', async () => {
    useTokenBridge(null)
    mock = mockHttp(() => [
      400,
      {
        code: 'validation_error',
        message: '입력값을 확인해 주세요.',
        details: { username: ['이미 사용 중인 아이디입니다.'] },
      },
    ])

    const error = await api.post('/auth/register/', {}).catch((e) => e)

    expect(error).toMatchObject({
      status: 400,
      code: 'validation_error',
      message: '입력값을 확인해 주세요.',
      details: { username: ['이미 사용 중인 아이디입니다.'] },
    })
    expect(getFieldErrors(error)).toEqual({ username: '이미 사용 중인 아이디입니다.' })
  })

  it('응답이 없으면 한국어 네트워크 오류 메시지를 쓴다', () => {
    const error = normalizeError({ code: 'ERR_NETWORK', message: 'Network Error' })
    expect(error.status).toBe(0)
    expect(error.code).toBe('network_error')
    expect(error.message).toMatch(/서버에 연결할 수 없습니다/)
  })

  it('형태가 다른 응답은 상태 코드별 기본 메시지를 쓴다', () => {
    const error = normalizeError({ response: { status: 500, data: '<html>' } })
    expect(error.code).toBe('server_error')
    expect(error.details).toBeNull()
    expect(error.message).not.toContain('html')
  })

  it('취소된 요청은 canceled 로 표시한다', () => {
    const error = normalizeError({ code: 'ERR_CANCELED', message: 'canceled' })
    expect(error.isCanceled).toBe(true)
  })
})

describe('refresh 실패 종류별 처리', () => {
  it.each([
    [429, 'throttled'],
    [500, 'server_error'],
    [503, 'server_error'],
  ])('refresh 가 %i 이면 세션을 유지하고 refresh 오류(%s)로 reject 한다', async (status, code) => {
    const { state, onSessionExpired } = useTokenBridge('old')
    mock = mockHttp((config) =>
      config.url === '/auth/token/refresh/' ? [status, null] : [401, { code: 'token_not_valid' }],
    )

    const error = await api.get('/users/me/').catch((e) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error.status).toBe(status)
    expect(error.code).toBe(code)
    expect(error.message).toMatch(/잠시 후 다시 시도해 주세요/)
    expect(onSessionExpired).not.toHaveBeenCalled()
    expect(state.token).toBe('old')
  })

  it('refresh 가 403 이어도 세션이 끝난 것으로 본다', async () => {
    const { state, onSessionExpired } = useTokenBridge('old')
    mock = mockHttp((config) =>
      config.url === '/auth/token/refresh/' ? [403, { code: 'account_inactive' }] : [401, {}],
    )

    await api.get('/users/me/').catch(() => {})

    expect(onSessionExpired).toHaveBeenCalledTimes(1)
    expect(state.token).toBeNull()
  })

  it('동시에 실패한 요청들이 있어도 세션 만료 콜백은 한 번만 부른다', async () => {
    const { onSessionExpired } = useTokenBridge('old')
    mock = mockHttp(async (config) => {
      if (config.url === '/auth/token/refresh/') {
        await tick(10)
        return [401, { code: 'token_not_valid' }]
      }
      return [401, {}]
    })

    await Promise.all(
      [api.get('/a/'), api.get('/b/'), api.get('/c/')].map((p) => p.catch(() => {})),
    )

    expect(onSessionExpired).toHaveBeenCalledTimes(1)
  })

  it('refresh 가 실패하는 사이 다시 로그인했으면(토큰이 바뀜) 새 세션을 끝내지 않는다', async () => {
    const { state, onSessionExpired } = useTokenBridge('old')
    mock = mockHttp(async (config) => {
      if (config.url === '/auth/token/refresh/') {
        state.token = 'fresh-login'
        return [401, { code: 'token_not_valid' }]
      }
      return [401, {}]
    })

    await api.get('/users/me/').catch(() => {})

    expect(onSessionExpired).not.toHaveBeenCalled()
    expect(state.token).toBe('fresh-login')
  })
})

describe('탭 사이 refresh 직렬화 (Web Locks)', () => {
  /** navigator.locks 흉내: 같은 이름의 잠금은 하나씩 순서대로 실행한다. */
  function fakeLocks() {
    const tails = new Map()
    const requested = []
    return {
      requested,
      request: vi.fn((name, callback) => {
        requested.push(name)
        const previous = tails.get(name) ?? Promise.resolve()
        const run = previous.then(() => callback({ name, mode: 'exclusive' }))
        tails.set(
          name,
          run.catch(() => {}),
        )
        return run
      }),
    }
  }

  it('navigator.locks 가 있으면 auth-refresh 잠금 안에서 refresh 한다', async () => {
    const locks = fakeLocks()
    vi.stubGlobal('navigator', { locks })
    const { state } = useTokenBridge('old')
    let inLock = false
    mock = mockHttp((config) => {
      if (config.url === '/auth/token/refresh/') {
        inLock = locks.request.mock.calls.length === 1
        return [200, { access: 'new' }]
      }
      return authHeader(config) === 'Bearer new' ? [200, { ok: true }] : [401, {}]
    })

    await expect(api.get('/users/me/')).resolves.toEqual({ ok: true })

    expect(locks.requested).toEqual([REFRESH_LOCK])
    expect(REFRESH_LOCK).toBe('auth-refresh')
    expect(inLock).toBe(true)
    expect(state.token).toBe('new')
  })

  it('다른 탭이 잠금을 쥐고 있으면 끝날 때까지 기다렸다가 refresh 한다', async () => {
    const locks = fakeLocks()
    vi.stubGlobal('navigator', { locks })
    useTokenBridge('old')
    let release
    // 다른 탭이 먼저 잠금을 잡고 있다.
    locks.request(REFRESH_LOCK, () => new Promise((resolve) => (release = resolve)))
    mock = mockHttp((config) =>
      config.url === '/auth/token/refresh/' ? [200, { access: 'new' }] : [200, { ok: true }],
    )

    const pending = refreshAccessToken()
    await tick(5)
    expect(mock.calls).toHaveLength(0)

    release()
    await expect(pending).resolves.toBe('new')
    expect(mock.calls).toHaveLength(1)
  })

  it('navigator.locks 가 없으면 탭 안 single-flight 로만 동작한다', async () => {
    vi.stubGlobal('navigator', {})
    useTokenBridge('old')
    mock = mockHttp(() => [200, { access: 'new' }])

    await Promise.all([refreshAccessToken(), refreshAccessToken()])

    expect(mock.calls).toHaveLength(1)
  })
})

describe('keepalive 요청', () => {
  it('keepalive: true 면 fetch keepalive 옵션을 붙인다(목 어댑터는 유지)', async () => {
    useTokenBridge('tok')
    mock = mockHttp(() => [200, { ok: true }])

    await api.put('/books/1/shelf/', { status: 'READ' }, { keepalive: true })

    expect(mock.calls[0].fetchOptions).toEqual({ keepalive: true })
    expect(authHeader(mock.calls[0])).toBe('Bearer tok')
  })
})
