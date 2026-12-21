/**
 * 인증 스토어 (명세 §6.1). 퍼시스턴스 없음 — access 토큰은 메모리에만 있다.
 *
 * - bootstrap(): 앱 시작 시 한 번. refresh 쿠키로 토큰을 받고 /users/me/ 를 불러온다. 절대 reject 하지 않는다.
 *   refresh 가 어떤 이유로든 실패하면(401 이든 일시적인 429·5xx·네트워크 오류든) 이번 페이지에서는 비로그인으로
 *   두고 다시 시도하지 않는다. 쿠키는 서버가 판단해 지우므로 여기서는 메모리 상태만 정리한다.
 * - login/register/googleLogin: 성공 시 세션을 채우고 user(Me)를 반환한다. 실패는 ApiError 로 reject.
 * - logout(): 서버 요청이 실패해도 로컬 세션은 비운다. 같은 브라우저의 다른 탭에도 알린다(BroadcastChannel).
 * - 스토어는 alert·router 를 쓰지 않는다. 화면 이동/토스트는 호출한 쪽에서 한다.
 */
import { computed, getCurrentScope, onScopeDispose, ref } from 'vue'
import { defineStore } from 'pinia'

import * as authApi from '@/api/auth'
import * as usersApi from '@/api/users'
import { configureHttpAuth, refreshAccessToken } from '@/api/http'

/** 탭 사이 로그아웃 알림 채널 이름 */
export const AUTH_CHANNEL = 'auth'

/** BroadcastChannel 이 없으면(jsdom·구형 브라우저) null */
function openAuthChannel() {
  if (typeof BroadcastChannel !== 'function') return null
  try {
    const channel = new BroadcastChannel(AUTH_CHANNEL)
    // Node(테스트)에서 열린 채널이 프로세스를 붙잡지 않게 한다. 브라우저에는 unref 가 없다.
    channel.unref?.()
    return channel
  } catch {
    return null
  }
}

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

  /** @type {Set<(info:{wasLoggedIn:boolean, reason:'expired'|'logout'}) => void>} */
  const sessionExpiredListeners = new Set()
  let bootstrapPromise = null
  /**
   * 세션이 바뀔 때마다(로그인·로그아웃·만료) 1씩 는다. 토큰 refresh 로는 바뀌지 않는다.
   * 진행 중이던 /users/me/ 응답이 이미 끝난(또는 다른 사용자의) 세션을 되살리지 않도록 비교한다.
   */
  let sessionEpoch = 0

  function setAccessToken(token) {
    accessToken.value = token || null
  }

  /** @param {{access:string, user:object}} data */
  function setSession(data) {
    sessionEpoch += 1
    accessToken.value = data.access
    me.value = data.user
  }

  /** 로컬 세션만 비운다(서버 요청 없음). */
  function reset() {
    sessionEpoch += 1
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
        const epoch = sessionEpoch
        try {
          await refreshAccessToken()
          const user = await usersApi.getMe()
          if (epoch === sessionEpoch) me.value = user
        } catch {
          // 401(세션 없음)이든 일시적인 오류든 이번 페이지에서는 비로그인으로 둔다(재시도 없음).
          // 그 사이 로그인했다면(epoch 변경) 새 세션은 건드리지 않는다.
          if (epoch === sessionEpoch) reset()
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
      broadcast({ type: 'logout' })
    }
  }

  /**
   * /users/me/ 를 다시 불러온다. 응답이 오기 전에 로그아웃했거나 다른 계정으로 바뀌었으면
   * 그 응답으로 me 를 되살리지 않고 현재 값을 돌려준다.
   */
  async function refreshMe() {
    const epoch = sessionEpoch
    const user = await usersApi.getMe()
    if (epoch === sessionEpoch && accessToken.value) me.value = user
    return me.value
  }

  /**
   * 세션이 끝났을 때(refresh 실패로 만료, 다른 탭에서 로그아웃) 호출될 콜백을 등록한다. 해제 함수를 반환한다.
   * @param {(info:{wasLoggedIn:boolean, reason:'expired'|'logout'}) => void} listener
   */
  function onSessionExpired(listener) {
    sessionExpiredListeners.add(listener)
    return () => sessionExpiredListeners.delete(listener)
  }

  /** @param {'expired'|'logout'} reason */
  function endSession(reason) {
    const wasLoggedIn = isLoggedIn.value
    reset()
    sessionExpiredListeners.forEach((listener) => listener({ wasLoggedIn, reason }))
  }

  /* ---------- 탭 사이 동기화: 한 탭에서 로그아웃하면 다른 탭도 로그아웃한다 ---------- */
  const channel = openAuthChannel()

  function broadcast(message) {
    try {
      channel?.postMessage(message)
    } catch {
      // 채널이 닫혔으면 무시한다.
    }
  }

  function onChannelMessage(event) {
    if (event?.data?.type !== 'logout') return
    if (!accessToken.value && !me.value) return
    endSession('logout')
  }

  channel?.addEventListener('message', onChannelMessage)
  if (getCurrentScope()) {
    onScopeDispose(() => {
      channel?.removeEventListener('message', onChannelMessage)
      channel?.close()
    })
  }

  configureHttpAuth({
    getAccessToken: () => accessToken.value,
    setAccessToken,
    onSessionExpired: () => endSession('expired'),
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
