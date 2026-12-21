import { computed, shallowRef, toValue } from 'vue'

import { listComments } from '@/api/comments'
import { usePaginatedList } from '@/composables/usePaginatedList'

/**
 * 한 스레드의 댓글 목록(오래된 순, "더 보기"로 다음 페이지). 상태는 호출한 컴포넌트에만 있다
 * — 다른 스레드로 바뀌면 컴포넌트를 key 로 다시 만들어 초기화한다(이전 스레드 댓글이 비치지 않게).
 *
 * 이번 화면에서 새로 쓴 댓글은 `posted` 에 따로 두고 목록 끝에 붙인다. 아직 안 불러온 페이지가 있을 때
 * 나중에 그 페이지를 불러와도 같은 댓글이 두 번 보이지 않도록 id 로 걸러 낸다.
 *
 * @param {import('vue').MaybeRefOrGetter<number>} threadId
 * @param {{pageSize?:number}} [options]
 */
export function useCommentList(threadId, { pageSize = 20 } = {}) {
  const list = usePaginatedList(
    (params, config) => listComments(toValue(threadId), params, config),
    { pageSize },
  )
  /** @type {import('vue').ShallowRef<object[]>} */
  const posted = shallowRef([])

  const comments = computed(() => {
    const postedIds = new Set(posted.value.map((c) => c.id))
    return [...list.items.value.filter((c) => !postedIds.has(c.id)), ...posted.value]
  })

  /** 서버 기준 전체 댓글 수 + 아직 목록 페이지로 받지 않은 새 댓글 수 */
  const total = computed(() => {
    const loadedIds = new Set(list.items.value.map((c) => c.id))
    return list.count.value + posted.value.filter((c) => !loadedIds.has(c.id)).length
  })

  /** 아직 불러오지 않은 댓글 수 */
  const remaining = computed(() => Math.max(0, total.value - comments.value.length))

  function add(comment) {
    posted.value = [...posted.value, comment]
  }

  function replace(updated) {
    const match = (c) => c.id === updated.id
    list.updateItem(match, () => updated)
    posted.value = posted.value.map((c) => (match(c) ? updated : c))
  }

  function remove(id) {
    list.removeItem((c) => c.id === id)
    posted.value = posted.value.filter((c) => c.id !== id)
  }

  return { list, comments, total, remaining, add, replace, remove }
}
