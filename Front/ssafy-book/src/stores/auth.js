/**
 * 인증 스토어 (명세 §6.1). 퍼시스턴스 없음 — access 토큰은 메모리에만 있다.
 *
 * - bootstrap(): 앱 시작 시 한 번. refresh 쿠키로 토큰을 받고 /users/me/ 를 불러온다. 절대 reject 하지 않는다.
 * - login/register/googleLogin: 성공 시 세션을 채우고 user(Me)를 반환한다. 실패는 ApiError 로 reject.
 * - logout(): 서버 요청이 실패해도 로컬 세션은 비운다.
 * - 스토어는 alert·router 를 쓰지 않는다. 화면 이동/토스트는 호출한 쪽에서 한다.
 */
import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import * as authApi from '@/api/auth'
import * as usersApi from '@/api/users'
import { configureHttpAuth, refreshAccessToken } from '@/api/http'

export const useAuthStore = defineStore('auth', () => {
  /** @type {import('vue').Ref<string|null>} */
  const accessToken = ref(null)
  /** @type {import('vue').Ref<object|null>} Me (명세 §4.1) */
  const me = ref(null)
  /** bootstrap 이 끝났는지 */
  const ready = ref(false)

  const isLoggedIn = computed(() => Boolean(accessToken.value && me.value))
  const isStaff = computed(() => Boolean(me.value?.is_staff))
  const username = computed(() => me.value?.username ?? null)

  /** @type {Set<(info:{wasLoggedIn:boolean}) => void>} */
  const sessionExpiredListeners = new Set()
  let bootstrapPromise = null

  function setAccessToken(token) {
    accessToken.value = token || null
  }

  /** @param {{access:string, user:object}} data */
  function setSession(data) {
    accessToken.value = data.access
    me.value = data.user
  }

  /** 로컬 세션만 비운다(서버 요청 없음). */
  function reset() {
    accessToken.value = null
    me.value = null
  }

  /** Me 의 일부만 갱신할 때(설정 저장, 팔로워 수 변경 등). */
  function setMe(next) {
    me.value = next ? { ...(me.value ?? {}), ...next } : null
  }

  function bootstrap() {
    if (!bootstrapPromise) {
      bootstrapPromise = (async () => {
        try {
          await refreshAccessToken()
          me.value = await usersApi.getMe()
        } catch {
          reset()
        } finally {
          ready.value = true
        }
        return isLoggedIn.value
      })()
    }
    return bootstrapPromise
  }

  async function login(credentials) {
    const data = await authApi.login(credentials)
    setSession(data)
    return data.user
  }

  async function register(payload) {
    const data = await authApi.register(payload)
    setSession(data)
    return data.user
  }

  /** @returns {Promise<{user:object, created:boolean}>} */
  async function googleLogin(credential) {
    const data = await authApi.googleLogin(credential)
    setSession(data)
    return { user: data.user, created: Boolean(data.created) }
  }

  async function logout() {
    try {
      await authApi.logout()
    } catch {
      // 서버 실패와 무관하게 로컬 세션은 비운다.
    } finally {
      reset()
    }
  }

  /** /users/me/ 를 다시 불러온다. */
  async function refreshMe() {
    me.value = await usersApi.getMe()
    return me.value
  }

  /**
   * refresh 실패로 세션이 만료됐을 때 호출될 콜백을 등록한다. 해제 함수를 반환한다.
   * @param {(info:{wasLoggedIn:boolean}) => void} listener
   */
  function onSessionExpired(listener) {
    sessionExpiredListeners.add(listener)
    return () => sessionExpiredListeners.delete(listener)
  }

  function handleSessionExpired() {
    const wasLoggedIn = isLoggedIn.value
    reset()
    sessionExpiredListeners.forEach((listener) => listener({ wasLoggedIn }))
  }

  configureHttpAuth({
    getAccessToken: () => accessToken.value,
    setAccessToken,
    onSessionExpired: handleSessionExpired,
  })

  return {
    accessToken,
    me,
    ready,
    isLoggedIn,
    isStaff,
    username,
    bootstrap,
    login,
    register,
    googleLogin,
    logout,
    refreshMe,
    setMe,
    reset,
    onSessionExpired,
  }
})
