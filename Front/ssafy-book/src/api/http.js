/**
 * 공용 axios 인스턴스 (명세 §6.1).
 *
 * - baseURL = `${VITE_API_BASE_URL || ''}/api/v1` (dev는 Vite 프록시로 같은 오리진)
 * - 요청: 메모리에 있는 access 토큰을 `Authorization: Bearer` 로 붙인다.
 * - 응답 401: refresh 를 single-flight 로 한 번만 시도하고 원 요청을 재시도한다.
 *   refresh 가 실패하면 authBridge.onSessionExpired() 를 부른다(스토어 초기화 + 리다이렉트).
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

/**
 * refresh 쿠키로 access 토큰을 새로 받는다. 동시에 여러 번 불려도 요청은 한 번만 나간다.
 * 성공하면 authBridge.setAccessToken 으로 저장하고 토큰을 반환한다. 실패하면 ApiError 로 reject.
 * @returns {Promise<string>}
 */
export function refreshAccessToken() {
  if (!refreshPromise) {
    refreshPromise = http
      .post(REFRESH_URL, null, { skipAuthRefresh: true, skipAuthHeader: true })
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
      .finally(() => {
        refreshPromise = null
      })
  }
  return refreshPromise
}

http.interceptors.request.use((config) => {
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
      // 네트워크 오류·타임아웃이면 세션은 그대로 두고 그 오류를 돌려준다.
      if (normalized.status === 0) throw normalized
      authBridge.onSessionExpired()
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
