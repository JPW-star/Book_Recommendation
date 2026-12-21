import { ref } from 'vue'

import { normalizeError } from '@/api/http'
import { likeThread, unlikeThread } from '@/api/threads'

/**
 * 스레드 좋아요 토글 — 낙관적 업데이트 후 서버 응답(`{liked, like_count}`)으로 맞추고, 실패하면 되돌린다.
 * 요청 중에는 다시 누를 수 없다(pending). 응답이 오기 전에 다른 스레드로 바뀌었으면 결과를 버린다.
 *
 * @param {import('vue').Ref<object|null>} thread  ThreadDetail 을 담은 ref(shallowRef 가능). 값을 통째로 바꿔 갱신한다.
 * @param {{onError?:(error:import('@/api/http').ApiError)=>void}} [options]
 * @returns {{pending:import('vue').Ref<boolean>, toggle:()=>Promise<boolean>}}
 *   toggle 은 서버 반영에 성공하면 true, 실패·무시되면 false.
 *
 * @example
 * const like = useThreadLike(thread, { onError: (e) => toast.error(e) })
 * <LikeButton :pressed="thread.is_liked" :busy="like.pending.value" @click="like.toggle" />
 */
export function useThreadLike(thread, { onError } = {}) {
  const pending = ref(false)

  function patch(id, values) {
    if (thread.value?.id !== id) return
    thread.value = { ...thread.value, ...values }
  }

  async function toggle() {
    const current = thread.value
    if (!current || pending.value) return false

    const { id } = current
    const previous = {
      is_liked: Boolean(current.is_liked),
      like_count: Number(current.like_count) || 0,
    }
    const liked = !previous.is_liked
    patch(id, {
      is_liked: liked,
      like_count: Math.max(0, previous.like_count + (liked ? 1 : -1)),
    })

    pending.value = true
    try {
      const result = await (liked ? likeThread(id) : unlikeThread(id))
      if (result && typeof result.liked === 'boolean') {
        patch(id, { is_liked: result.liked, like_count: Number(result.like_count) || 0 })
      }
      return true
    } catch (error) {
      patch(id, previous)
      onError?.(normalizeError(error))
      return false
    } finally {
      pending.value = false
    }
  }

  return { pending, toggle }
}
