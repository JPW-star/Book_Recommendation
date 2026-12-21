import { reactive } from 'vue'

import * as usersApi from '@/api/users'
import { useRequireAuth } from '@/composables/useRequireAuth'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'

/**
 * 팔로우/언팔로우 낙관적 토글.
 *
 * 1) 누르는 즉시 apply() 로 화면 상태를 뒤집고(팔로워 수 ±1), 로그인한 내 followings_count 도 ±1 한다.
 * 2) 서버 응답 `{following, followers_count}` 가 오면 그 값으로 다시 apply() 한다(서버가 기준).
 * 3) 실패하면 이전 상태로 되돌리고 토스트로 알린다.
 * 같은 사용자에 대한 요청이 진행 중이면 다시 눌러도 무시한다(연타 방지).
 *
 * @param {{requireAuth?: () => boolean}} [options]  테스트 등에서 로그인 확인 함수를 바꿀 때
 *
 * @example
 * const { toggle, isPending } = useFollowToggle()
 * toggle({
 *   username: user.username, following: user.is_following, followersCount: user.followers_count,
 *   apply: ({ following, followersCount }) => { user.value = { ...user.value, is_following: following, ... } },
 * })
 */
export function useFollowToggle({ requireAuth } = {}) {
  const auth = useAuthStore()
  const toast = useToast()
  const guard = requireAuth ?? useRequireAuth().requireAuth
  const pending = reactive(new Set())

  function adjustMyFollowings(delta) {
    if (!delta || !auth.me) return
    const current = Number(auth.me.followings_count) || 0
    auth.setMe({ followings_count: Math.max(0, current + delta) })
  }

  /**
   * @param {{username:string, following:boolean, followersCount?:number|null,
   *   apply:(state:{following:boolean, followersCount:number|null}) => void}} target
   * @returns {Promise<boolean>} 서버 반영까지 성공하면 true
   */
  async function toggle({ username, following, followersCount = null, apply }) {
    if (!username || pending.has(username)) return false
    if (!guard('팔로우하려면 로그인이 필요해요.')) return false
    if (auth.username && auth.username === username) return false

    const previous = { following: Boolean(following), followersCount }
    const nextFollowing = !previous.following
    const delta = nextFollowing ? 1 : -1
    const optimisticCount =
      typeof followersCount === 'number' ? Math.max(0, followersCount + delta) : null

    apply({ following: nextFollowing, followersCount: optimisticCount })
    adjustMyFollowings(delta)
    pending.add(username)

    try {
      const res = nextFollowing
        ? await usersApi.followUser(username)
        : await usersApi.unfollowUser(username)
      const serverFollowing = typeof res?.following === 'boolean' ? res.following : nextFollowing
      // 서버가 다른 결과를 돌려주면(이미 팔로우 중이었음 등) 내 팔로잉 수 보정을 되돌린다.
      if (serverFollowing !== nextFollowing) adjustMyFollowings(-delta)
      apply({
        following: serverFollowing,
        followersCount:
          typeof res?.followers_count === 'number' ? res.followers_count : optimisticCount,
      })
      return true
    } catch (error) {
      apply(previous)
      adjustMyFollowings(-delta)
      toast.error(error)
      return false
    } finally {
      pending.delete(username)
    }
  }

  /** @param {string} username */
  const isPending = (username) => pending.has(username)

  return { toggle, isPending }
}
