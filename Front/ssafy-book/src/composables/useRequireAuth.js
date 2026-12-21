import { storeToRefs } from 'pinia'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { useToast } from './useToast'

/**
 * 로그인이 필요한 동작(좋아요, 팔로우, 서재 담기 등) 앞에서 쓴다.
 * 로그인돼 있으면 true, 아니면 안내 토스트를 띄우고 /signin?redirect=현재경로 로 보낸 뒤 false.
 *
 * @example
 * const { requireAuth } = useRequireAuth()
 * async function onLike() { if (!requireAuth()) return; ... }
 */
export function useRequireAuth() {
  const auth = useAuthStore()
  const { isLoggedIn } = storeToRefs(auth)
  const router = useRouter()
  const route = useRoute()
  const toast = useToast()

  /** @param {string} [message] */
  function requireAuth(message = '로그인이 필요한 기능이에요.') {
    if (auth.isLoggedIn) return true
    toast.info(message)
    router.push({ name: 'signin', query: { redirect: route.fullPath } })
    return false
  }

  return { isLoggedIn, requireAuth }
}
