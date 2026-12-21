import { afterEach, describe, expect, it, vi } from 'vitest'

import { ApiError, api, configureHttpAuth, getFieldErrors, normalizeError } from '@/api/http'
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
