/**
 * 공용 axios 인스턴스 (명세 §6.1).
 *
 * - baseURL = `${VITE_API_BASE_URL || ''}/api/v1` (dev는 Vite 프록시로 같은 오리진)
 * - 요청: 메모리에 있는 access 토큰을 `Authorization: Bearer` 로 붙인다.
 * - 응답 401: refresh 를 single-flight 로 한 번만 시도하고 원 요청을 재시도한다.
 *   여러 탭이 동시에 refresh 하지 않도록 Web Locks(`navigator.locks`)로 탭 사이에서도 직렬화한다.
 *   refresh 가 401/403 이면(세션 종료) authBridge.onSessionExpired() 를 부른다(스토어 초기화 + 리다이렉트).
 *   429·5xx·네트워크 오류는 일시적인 실패로 보고 세션을 그대로 둔 채 그 오류로 reject 한다.
 * - `keepalive: true` 요청은 페이지를 닫는 중에도 끝까지 가도록 fetch keepalive 로 보낸다(최선 노력).
 * - 모든 실패는 ApiError `{status, code, message, details}` 로 정규화해서 reject 한다.
 *
 * 토큰 상태는 auth 스토어가 갖고, 이 모듈은 configureHttpAuth() 로 받은 콜백만 쓴다
 * (스토어 ↔ http 순환 import 방지).
 */
import axios from 'axios'

export const API_PREFIX = '/api/v1'
export const REFRESH_URL = '/auth/token/refresh/'

const NETWORK_MESSAGE = '서버에 연결할 수 없습니다. 네트워크 상태를 확인해 주세요.'
const TIMEOUT_MESSAGE = '요청 시간이 초과되었습니다. 잠시 후 다시 시도해 주세요.'

const STATUS_FALLBACK = {
  400: ['validation_error', '입력값을 다시 확인해 주세요.'],
  401: ['not_authenticated', '로그인이 필요합니다.'],
  403: ['permission_denied', '권한이 없습니다.'],
  404: ['not_found', '요청한 정보를 찾을 수 없습니다.'],
  409: ['conflict', '이미 처리된 요청입니다.'],
  413: ['payload_too_large', '요청 크기가 너무 큽니다.'],
  429: ['throttled', '요청이 너무 많습니다. 잠시 후 다시 시도해 주세요.'],
}

/** 정규화된 API 에러. `error.message` 는 그대로 사용자에게 보여 줄 수 있는 한국어 문장이다. */
export class ApiError extends Error {
  /**
   * @param {{status:number, code:string, message:string, details?:Record<string,string[]>|null, cause?:unknown}} init
   */
  constructor({ status, code, message, details = null, cause }) {
    super(message, cause ? { cause } : undefined)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }

  /** 요청이 AbortController 로 취소된 경우 true. 사용자에게 알리지 않는다. */
  get isCanceled() {
    return this.code === 'canceled'
  }
}

/**
 * axios 에러(또는 임의의 값)를 ApiError 로 바꾼다. 백엔드 에러 형태(명세 §1.2)를 그대로 따른다.
 * @param {unknown} error
 * @returns {ApiError}
 */
export function normalizeError(error) {
  if (error instanceof ApiError) return error

  if (axios.isCancel(error) || error?.code === 'ERR_CANCELED') {
    return new ApiError({
      status: 0,
      code: 'canceled',
      message: '요청이 취소되었습니다.',
      cause: error,
    })
  }

  const response = error?.response
  if (!response) {
    const isTimeout = error?.code === 'ECONNABORTED' || error?.code === 'ETIMEDOUT'
    return new ApiError({
      status: 0,
      code: isTimeout ? 'timeout' : 'network_error',
      message: isTimeout ? TIMEOUT_MESSAGE : NETWORK_MESSAGE,
      cause: error,
    })
  }

  const { status } = response
  const data = response.data && typeof response.data === 'object' ? response.data : {}
  const [fallbackCode, fallbackMessage] = STATUS_FALLBACK[status] ?? [
    status >= 500 ? 'server_error' : 'error',
    status >= 500
      ? '서버에 문제가 발생했습니다. 잠시 후 다시 시도해 주세요.'
      : '요청을 처리하지 못했습니다.',
  ]

  return new ApiError({
    status,
    code: typeof data.code === 'string' ? data.code : fallbackCode,
    message: typeof data.message === 'string' && data.message ? data.message : fallbackMessage,
    details: data.details && typeof data.details === 'object' ? data.details : null,
    cause: error,
  })
}

/**
 * ApiError.details(`{field: [msg, ...]}`)를 `{field: 'msg'}` 로 바꾼다. FormField의 error prop에 바로 쓴다.
 * @param {unknown} error
 * @returns {Record<string, string>}
 */
export function getFieldErrors(error) {
  const details = error?.details
  if (!details || typeof details !== 'object') return {}
  return Object.fromEntries(
    Object.entries(details).map(([field, messages]) => [
      field,
      Array.isArray(messages) ? String(messages[0] ?? '') : String(messages),
    ]),
  )
}

/* ------------------------------------------------------------------ */
/* Auth bridge                                                         */
/* ------------------------------------------------------------------ */

const authBridge = {
  /** @returns {string|null} */
  getAccessToken: () => null,
  /** @param {string|null} _token */
  setAccessToken: (_token) => {},
  /** refresh 실패 → 세션 만료 처리 */
  onSessionExpired: () => {},
}

/**
 * auth 스토어가 자신을 연결할 때 쓴다.
 * @param {Partial<typeof authBridge>} bridge
 */
export function configureHttpAuth(bridge) {
  Object.assign(authBridge, bridge)
}

/* ------------------------------------------------------------------ */
/* Instance                                                            */
/* ------------------------------------------------------------------ */

const baseURL = `${(import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '')}${API_PREFIX}`

export const http = axios.create({
  baseURL,
  withCredentials: true,
  timeout: 15000,
  headers: { Accept: 'application/json' },
})

let refreshPromise = null

/** 탭 사이 refresh 직렬화에 쓰는 Web Locks 이름 */
export const REFRESH_LOCK = 'auth-refresh'

/**
 * Web Locks 가 있으면 다른 탭과 겹치지 않게 fn 을 실행한다(없으면 그냥 실행 — 탭 안 single-flight 만).
 * 같은 refresh 쿠키로 두 탭이 동시에 회전을 요청하면 한쪽이 재사용으로 거절될 수 있어서다.
 * 잠금 안에서는 그냥 refresh 를 부른다. 앞선 탭이 쿠키를 회전했다면 브라우저가 새 쿠키를 보내고,
 * 거의 동시에 겹친 중복 요청은 서버의 유예 시간(같은 새 토큰 쌍을 돌려줌)이 처리한다.
 * @template T
 * @param {() => Promise<T>} fn
 * @returns {Promise<T>}
 */
function withRefreshLock(fn) {
  const locks = typeof navigator !== 'undefined' ? navigator.locks : undefined
  if (locks && typeof locks.request === 'function') {
    return locks.request(REFRESH_LOCK, () => fn())
  }
  return fn()
}

/**
 * refresh 실패가 세션 종료를 뜻하는지. 401/403 만 그렇다(쿠키 없음·만료·재사용·비활성 계정).
 * 429(throttle)·5xx·네트워크 오류·타임아웃은 일시적인 실패라 세션을 유지한다.
 * @param {unknown} error  ApiError
 */
export function isSessionEndingError(error) {
  return error?.status === 401 || error?.status === 403
}

/**
 * refresh 쿠키로 access 토큰을 새로 받는다. 동시에 여러 번 불려도 요청은 한 번만 나간다
 * (탭 안은 single-flight, 탭 사이는 Web Locks). 성공하면 authBridge.setAccessToken 으로 저장하고 토큰을 반환한다.
 * 실패하면 정규화한 ApiError 로 reject 한다. 세션이 끝났는지는 isSessionEndingError 로 판단한다.
 * @returns {Promise<string>}
 */
export function refreshAccessToken() {
  if (!refreshPromise) {
    refreshPromise = withRefreshLock(() =>
      http.post(REFRESH_URL, null, { skipAuthRefresh: true, skipAuthHeader: true }),
    )
      .then((response) => {
        const token = response.data?.access
        if (!token) {
          throw new ApiError({
            status: response.status,
            code: 'invalid_refresh_response',
            message: '로그인 정보를 갱신하지 못했습니다.',
          })
        }
        authBridge.setAccessToken(token)
        return token
      })
      .catch((error) => {
        throw normalizeError(error)
      })
      .finally(() => {
        refreshPromise = null
      })
  }
  return refreshPromise
}

http.interceptors.request.use((config) => {
  if (config.keepalive) {
    // 탭을 닫는 중에도 요청이 끝까지 가도록 fetch keepalive 로 보낸다. 테스트의 목 어댑터(함수)는 그대로 둔다.
    config.fetchOptions = { ...config.fetchOptions, keepalive: true }
    if (typeof config.adapter !== 'function' && typeof fetch === 'function') {
      config.adapter = 'fetch'
    }
  }
  if (config.skipAuthHeader) return config
  const token = authBridge.getAccessToken()
  if (token) {
    config.headers.set('Authorization', `Bearer ${token}`)
    config.sentToken = token
  }
  return config
})

http.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error?.config
    const status = error?.response?.status

    const canRefresh =
      status === 401 &&
      config &&
      !config.skipAuthRefresh &&
      !config.authRetried &&
      // 토큰 없이 보낸 요청(비로그인 사용자)은 refresh 해도 의미가 없다.
      Boolean(config.sentToken)

    if (!canRefresh) throw normalizeError(error)

    try {
      const current = authBridge.getAccessToken()
      // 다른 요청이 이미 토큰을 갱신했다면 refresh 없이 바로 재시도한다.
      if (!current || current === config.sentToken) {
        await refreshAccessToken()
      }
    } catch (refreshError) {
      const normalized = normalizeError(refreshError)
      // 429·5xx·네트워크 오류·타임아웃은 일시적인 실패다. 세션은 그대로 두고 그 오류를 돌려준다.
      if (!isSessionEndingError(normalized)) throw normalized
      // 세션이 이 요청을 보낸 그대로일 때만 끝낸다. 이미 비워졌거나(다른 요청이 처리함·로그아웃)
      // 그 사이 다시 로그인해 토큰이 바뀌었다면 건드리지 않는다.
      if (authBridge.getAccessToken() === config.sentToken) authBridge.onSessionExpired()
      throw normalizeError(error)
    }

    config.authRetried = true
    try {
      return await http.request(config)
    } catch (retryError) {
      throw normalizeError(retryError)
    }
  },
)

/** response.data 만 꺼내는 얇은 래퍼. 모든 도메인 모듈이 이것을 쓴다. */
export const api = {
  get: (url, config) => http.get(url, config).then((r) => r.data),
  post: (url, data, config) => http.post(url, data, config).then((r) => r.data),
  put: (url, data, config) => http.put(url, data, config).then((r) => r.data),
  patch: (url, data, config) => http.patch(url, data, config).then((r) => r.data),
  delete: (url, config) => http.delete(url, config).then((r) => r.data),
}

export default http
