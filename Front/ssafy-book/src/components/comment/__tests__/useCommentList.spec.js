import { beforeEach, describe, expect, it, vi } from 'vitest'
import { effectScope } from 'vue'

import { listComments } from '@/api/comments'
import { useCommentList } from '@/components/comment/useCommentList'
import { tick } from '@/test/mockAdapter'

vi.mock('@/api/comments', () => ({ listComments: vi.fn() }))

const c = (id) => ({ id, content: `c${id}` })

function run(threadId = 1) {
  const scope = effectScope()
  const state = scope.run(() => useCommentList(threadId, { pageSize: 2 }))
  return { ...state, stop: () => scope.stop() }
}

beforeEach(() => vi.mocked(listComments).mockReset())

describe('useCommentList', () => {
  it('해당 스레드의 댓글을 오래된 순 페이지로 불러온다', async () => {
    vi.mocked(listComments).mockResolvedValue({ count: 2, next: null, results: [c(1), c(2)] })
    const state = run(7)
    await tick()

    expect(listComments).toHaveBeenCalledWith(
      7,
      expect.objectContaining({ page: 1 }),
      expect.anything(),
    )
    expect(state.comments.value.map((x) => x.id)).toEqual([1, 2])
    expect(state.total.value).toBe(2)
    state.stop()
  })

  it('새 댓글은 끝에 붙고, 나중에 그 페이지를 불러와도 두 번 보이지 않는다', async () => {
    vi.mocked(listComments)
      .mockResolvedValueOnce({ count: 3, next: 'p2', results: [c(1), c(2)] })
      .mockResolvedValueOnce({ count: 4, next: null, results: [c(3), c(4)] })
    const state = run()
    await tick()

    state.add(c(4))
    expect(state.comments.value.map((x) => x.id)).toEqual([1, 2, 4])
    expect(state.total.value).toBe(4)
    expect(state.remaining.value).toBe(1)

    await state.list.loadMore()
    expect(state.comments.value.map((x) => x.id)).toEqual([1, 2, 3, 4])
    expect(state.total.value).toBe(4)
    expect(state.remaining.value).toBe(0)
    state.stop()
  })

  it('수정·삭제는 불러온 목록과 새 댓글 모두에 반영된다', async () => {
    vi.mocked(listComments).mockResolvedValue({ count: 1, next: null, results: [c(1)] })
    const state = run()
    await tick()
    state.add(c(2))

    state.replace({ id: 1, content: '고침' })
    state.replace({ id: 2, content: '새로 고침' })
    expect(state.comments.value.map((x) => x.content)).toEqual(['고침', '새로 고침'])

    state.remove(1)
    state.remove(2)
    expect(state.comments.value).toEqual([])
    expect(state.total.value).toBe(0)
    state.stop()
  })
})
