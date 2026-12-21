import { onBeforeUnmount, onMounted, ref, toValue } from 'vue'

const GSI_SRC = 'https://accounts.google.com/gsi/client'

let scriptPromise = null
let initializedClientId = null
let activeHandler = null

/** GIS 스크립트를 로드한다. 이미 있으면 바로 resolve. 실패하면 다음 호출에서 다시 시도한다. */
export function loadGoogleIdentity() {
  if (typeof window === 'undefined') return Promise.reject(new Error('no window'))
  if (window.google?.accounts?.id) return Promise.resolve(window.google)
  if (!scriptPromise) {
    scriptPromise = new Promise((resolve, reject) => {
      const script = document.createElement('script')
      script.src = GSI_SRC
      script.async = true
      script.defer = true
      script.onload = () =>
        window.google?.accounts?.id
          ? resolve(window.google)
          : reject(new Error('Google Identity Services를 초기화하지 못했습니다.'))
      script.onerror = () => {
        script.remove()
        scriptPromise = null
        reject(new Error('Google 로그인 스크립트를 불러오지 못했습니다.'))
      }
      document.head.appendChild(script)
    }).catch((error) => {
      scriptPromise = null
      throw error
    })
  }
  return scriptPromise
}

/**
 * "Google로 로그인" 버튼 (Google Identity Services, 명세 §6.1-5).
 *
 * - GIS 스크립트를 처음 필요할 때 한 번만 동적으로 로드한다(index.html 에 두지 않는다).
 * - `google.accounts.id.initialize` 는 페이지당 한 번만 부르고, credential 콜백은 현재 마운트된
 *   컴포넌트의 핸들러로 전달한다(로그인 ↔ 가입 화면을 오가도 리스너가 쌓이지 않는다).
 * - VITE_GOOGLE_CLIENT_ID 가 없으면 available=false 이고 아무것도 로드하지 않는다(버튼 컨테이너는 v-if 로 숨긴다).
 *
 * @param {{
 *   button: import('vue').Ref<HTMLElement|null>,
 *   onCredential: (credential:string) => void | Promise<void>,
 *   text?: 'signin_with'|'signup_with'|'continue_with',
 *   onError?: (error:Error) => void,
 * }} options
 * @returns {{available:boolean, ready:import('vue').Ref<boolean>, error:import('vue').Ref<Error|null>}}
 *
 * @example
 * const googleButton = ref(null)
 * const { available } = useGoogleSignIn({
 *   button: googleButton,
 *   onCredential: async (credential) => { await auth.googleLogin(credential); router.replace(...) },
 * })
 * // <div v-if="available" ref="googleButton" />
 */
export function useGoogleSignIn({ button, onCredential, text = 'signin_with', onError }) {
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID
  const available = Boolean(clientId)
  const ready = ref(false)
  const error = ref(null)

  let disposed = false
  const handler = (response) => {
    if (response?.credential) onCredential(response.credential)
  }

  onMounted(async () => {
    if (!available) return
    try {
      const google = await loadGoogleIdentity()
      const el = toValue(button)
      if (disposed || !el) return

      if (initializedClientId !== clientId) {
        google.accounts.id.initialize({
          client_id: clientId,
          callback: (response) => activeHandler?.(response),
          ux_mode: 'popup',
          auto_select: false,
          cancel_on_tap_outside: true,
          context: text === 'signup_with' ? 'signup' : 'signin',
        })
        initializedClientId = clientId
      }
      activeHandler = handler

      const width = Math.min(400, Math.max(200, Math.round(el.clientWidth || 320)))
      el.replaceChildren()
      google.accounts.id.renderButton(el, {
        type: 'standard',
        theme: 'outline',
        size: 'large',
        text,
        shape: 'pill',
        logo_alignment: 'center',
        width,
        locale: 'ko',
      })
      ready.value = true
    } catch (e) {
      if (disposed) return
      error.value = e
      onError?.(e)
    }
  })

  onBeforeUnmount(() => {
    disposed = true
    if (activeHandler === handler) activeHandler = null
    toValue(button)?.replaceChildren()
    window.google?.accounts?.id?.cancel?.()
  })

  return { available, ready, error }
}
