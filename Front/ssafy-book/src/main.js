import { createApp } from 'vue'
import { createPinia } from 'pinia'

import '@/assets/styles/tokens.css'
import '@/assets/styles/base.css'
import '@/assets/styles/utilities.css'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'
import { useToast } from './composables/useToast'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)

// 스토어를 먼저 만들어 http 인터셉터와 연결한다(토큰 getter/setter, 세션 만료 콜백).
const auth = useAuthStore(pinia)

// 세션이 끝나면(refresh 실패로 만료, 다른 탭에서 로그아웃): 로그인 필요한 화면이면 로그인으로 보내고,
// 원래 로그인 상태였다면 알린다.
auth.onSessionExpired(({ wasLoggedIn, reason }) => {
  const current = router.currentRoute.value
  if (wasLoggedIn) {
    useToast().info(
      reason === 'logout'
        ? '다른 탭에서 로그아웃했어요.'
        : '로그인이 만료되었어요. 다시 로그인해 주세요.',
    )
  }
  if (current.meta.requiresAuth) {
    router.replace({ name: 'signin', query: { redirect: current.fullPath } })
  }
})

app.use(router)

app.mount('#app')
