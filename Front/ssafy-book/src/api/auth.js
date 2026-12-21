/**
 * 인증 API (명세 §4.2). 토큰 저장은 auth 스토어가 담당한다.
 * 로그인·가입·구글·로그아웃·refresh 요청은 401 이어도 refresh 재시도를 하지 않는다.
 */
import { api, refreshAccessToken } from './http'

const NO_REFRESH = { skipAuthRefresh: true, skipAuthHeader: true }

/**
 * 🔓 공개 인증 설정. 구글 로그인 client id 는 빌드 환경변수가 아니라 서버가 알려 준다.
 * @returns {Promise<{google_client_id: string|null}>} null 이면 구글 로그인을 쓰지 않는다
 */
export const getAuthConfig = (config) => api.get('/auth/config/', { ...NO_REFRESH, ...config })

/**
 * @param {{username:string, email:string, password1:string, password2:string}} payload
 * @returns {Promise<{access:string, user:object}>} 201 + refresh 쿠키
 */
export const register = (payload) => api.post('/auth/register/', payload, NO_REFRESH)

/**
 * @param {{username:string, password:string}} credentials
 * @returns {Promise<{access:string, user:object}>} 401 `invalid_credentials`
 */
export const login = (credentials) => api.post('/auth/login/', credentials, NO_REFRESH)

/**
 * refresh 쿠키로 access 토큰을 갱신한다(single-flight). 새 토큰 문자열을 반환한다.
 * @returns {Promise<string>}
 */
export const refreshToken = () => refreshAccessToken()

/** 204. refresh 토큰을 블랙리스트에 넣고 쿠키를 지운다. */
export const logout = () => api.post('/auth/logout/', null, NO_REFRESH)

/**
 * Google Identity Services credential(ID 토큰)로 로그인/가입.
 * @param {string} credential
 * @returns {Promise<{access:string, user:object, created:boolean}>} 400 `invalid_google_token` / 409 `email_conflict`
 */
export const googleLogin = (credential) => api.post('/auth/google/', { credential }, NO_REFRESH)

/**
 * @param {{old_password:string, new_password1:string, new_password2:string}} payload
 * @returns {Promise<void>} 204
 */
export const changePassword = (payload) => api.post('/auth/password/change/', payload)
