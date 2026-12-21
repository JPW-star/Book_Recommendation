import { beforeEach, describe, expect, it, vi } from 'vitest'
import { shallowRef } from 'vue'

import { ApiError } from '@/api/http'
import { likeThread, unlikeThread } from '@/api/threads'
import { useThreadLike } from '@/components/thread/useThreadLike'

vi.mock('@/api/threads', () => ({
  likeThread: vi.fn(),
  unlikeThread: vi.fn(),
}))

function deferred() {
  let resolve
  let reject
  const promise = new Promise((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

beforeEach(() => {
  vi.mocked(likeThread).mockReset()
  vi.mocked(unlikeThread).mockReset()
})

describe('useThreadLike', () => {
  it('누르는 즉시 낙관적으로 바뀌고 서버 응답으로 맞춘다', async () => {
    const thread = shallowRef({ id: 1, is_liked: false, like_count: 3 })
    const request = deferred()
    vi.mocked(likeThread).mockReturnValue(request.promise)
    const like = useThreadLike(thread)

    const pending = like.toggle()
    expect(thread.value).toMatchObject({ is_liked: true, like_count: 4 })
    expect(like.pending.value).toBe(true)
    expect(likeThread).toHaveBeenCalledWith(1)

    request.resolve({ liked: true, like_count: 10 })
    await expect(pending).resolves.toBe(true)
    expect(thread.value).toMatchObject({ is_liked: true, like_count: 10 })
    expect(like.pending.value).toBe(false)
  })

  it('좋아요 취소는 DELETE 를 보내고 카운트를 줄인다', async () => {
    const thread = shallowRef({ id: 2, is_liked: true, like_count: 1 })
    vi.mocked(unlikeThread).mockResolvedValue({ liked: false, like_count: 0 })
    const like = useThreadLike(thread)

    await like.toggle()
    expect(unlikeThread).toHaveBeenCalledWith(2)
    expect(likeThread).not.toHaveBeenCalled()
    expect(thread.value).toMatchObject({ is_liked: false, like_count: 0 })
  })

  it('실패하면 이전 상태로 되돌리고 onError 를 부른다', async () => {
    const thread = shallowRef({ id: 3, is_liked: false, like_count: 5, title: 't' })
    const error = new ApiError({ status: 500, code: 'server_error', message: '서버 오류' })
    vi.mocked(likeThread).mockRejectedValue(error)
    const onError = vi.fn()
    const like = useThreadLike(thread, { onError })

    await expect(like.toggle()).resolves.toBe(false)
    expect(thread.value).toEqual({ id: 3, is_liked: false, like_count: 5, title: 't' })
    expect(onError).toHaveBeenCalledWith(error)
    expect(like.pending.value).toBe(false)
  })

  it('요청 중에는 다시 눌러도 요청을 보내지 않는다', async () => {
    const thread = shallowRef({ id: 4, is_liked: false, like_count: 0 })
    const request = deferred()
    vi.mocked(likeThread).mockReturnValue(request.promise)
    const like = useThreadLike(thread)

    const first = like.toggle()
    await expect(like.toggle()).resolves.toBe(false)
    expect(likeThread).toHaveBeenCalledTimes(1)
    expect(thread.value.like_count).toBe(1)

    request.resolve({ liked: true, like_count: 1 })
    await first
  })

  it('응답 전에 다른 스레드로 바뀌면 결과·롤백을 새 스레드에 적용하지 않는다', async () => {
    const thread = shallowRef({ id: 5, is_liked: false, like_count: 0 })
    const request = deferred()
    vi.mocked(likeThread).mockReturnValue(request.promise)
    const like = useThreadLike(thread)

    const pending = like.toggle()
    thread.value = { id: 6, is_liked: false, like_count: 7 }
    request.reject(new ApiError({ status: 500, code: 'server_error', message: 'x' }))
    await pending
    expect(thread.value).toEqual({ id: 6, is_liked: false, like_count: 7 })
  })
})
