/**
 * 테스트용 axios 어댑터. handler(config) 가 [status, data] 를 돌려주면 그 응답을 만든다.
 * 2xx 가 아니면 axios 와 같은 AxiosError 로 reject 한다. 'network' 를 돌려주면 네트워크 오류.
 */
import { AxiosError } from 'axios'

import { http } from '@/api/http'

export function reply(config, status, data = null) {
  const response = { data, status, statusText: String(status), headers: {}, config, request: {} }
  if (status >= 200 && status < 300) return response
  throw new AxiosError(
    `Request failed with status code ${status}`,
    status >= 500 ? AxiosError.ERR_BAD_RESPONSE : AxiosError.ERR_BAD_REQUEST,
    config,
    {},
    response,
  )
}

/**
 * @param {(config: import('axios').InternalAxiosRequestConfig) => [number, any] | 'network' | Promise<[number, any] | 'network'>} handler
 * @returns {{calls: import('axios').InternalAxiosRequestConfig[], restore: () => void}}
 */
export function mockHttp(handler) {
  const original = http.defaults.adapter
  const calls = []
  http.defaults.adapter = async (config) => {
    calls.push(config)
    const result = await handler(config)
    if (result === 'network') {
      throw new AxiosError('Network Error', AxiosError.ERR_NETWORK, config, {})
    }
    const [status, data] = result
    return reply(config, status, data)
  }
  return {
    calls,
    restore: () => {
      http.defaults.adapter = original
    },
  }
}

/** 요청에 붙은 Authorization 헤더 */
export const authHeader = (config) =>
  config.headers?.get?.('Authorization') ?? config.headers?.Authorization ?? null

export const tick = (ms = 0) => new Promise((resolve) => setTimeout(resolve, ms))
