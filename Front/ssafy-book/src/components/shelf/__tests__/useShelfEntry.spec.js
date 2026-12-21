import { afterEach, describe, expect, it, vi } from 'vitest'
import { effectScope } from 'vue'

import {
  RATING_SAVE_DELAY,
  todayInSeoul,
  toShelfPayload,
  useShelfEntry,
  withStatus,
} from '@/components/shelf/useShelfEntry'
import { mockHttp, tick } from '@/test/mockAdapter'

const ENTRY = {
  id: 11,
  status: 'WISH',
  rating: null,
  started_at: null,
  finished_at: null,
  updated_at: '2026-12-01T09:00:00+09:00',
}

function deferred() {
  let resolve
  const promise = new Promise((r) => (resolve = r))
  return { promise, resolve }
}

const body = (config) => (config.data ? JSON.parse(config.data) : null)

/** PUT 이면 받은 값을 그대로 저장한 ShelfOut 을 돌려주는 서버 */
const echoServer = (config) => {
  if (config.method === 'delete') return [204, null]
  return [200, { id: 11, ...body(config), updated_at: '2026-12-21T10:00:00+09:00' }]
}

let mock

afterEach(() => {
  mock?.restore()
  vi.useRealTimers()
})

describe('withStatus / toShelfPayload', () => {
  it('상태별 날짜 규칙', () => {
    const today = '2026-12-21'
    expect(withStatus(null, 'WISH', today)).toMatchObject({ started_at: null, finished_at: null })
    expect(withStatus(null, 'READING', today)).toMatchObject({
      started_at: today,
      finished_at: null,
    })
    expect(withStatus({ ...ENTRY, started_at: '2026-12-01' }, 'READ', today)).toMatchObject({
      started_at: '2026-12-01',
      finished_at: today,
    })
    expect(
      withStatus({ ...ENTRY, started_at: '2026-12-01', finished_at: '2026-12-10' }, 'WISH', today),
    ).toMatchObject({ started_at: null, finished_at: null })
  })

  it('요청 body 는 status/rating/started_at/finished_at 만 담는다', () => {
    expect(toShelfPayload(ENTRY)).toEqual({
      status: 'WISH',
      rating: null,
      started_at: null,
      finished_at: null,
    })
    expect(toShelfPayload(null)).toBeNull()
  })

  it('todayInSeoul 은 서울 날짜(YYYY-MM-DD)다', () => {
    // UTC 2026-12-20 16:00 = KST 2026-12-21 01:00
    expect(todayInSeoul(new Date('2026-12-20T16:00:00Z'))).toBe('2026-12-21')
  })
})

describe('useShelfEntry — 낙관적 업데이트', () => {
  it('상태를 고르면 즉시 보이고, 응답이 오면 서버 값으로 바꾼다', async () => {
    const gate = deferred()
    mock = mockHttp(async (config) => {
      await gate.promise
      return echoServer(config)
    })
    const shelf = useShelfEntry(7, null)

    const pending = shelf.setStatus('WISH')
    expect(shelf.entry.value).toMatchObject({ status: 'WISH' })
    expect(shelf.saving.value).toBe(true)

    gate.resolve()
    await pending

    expect(mock.calls).toHaveLength(1)
    expect(mock.calls[0].method).toBe('put')
    expect(mock.calls[0].url).toBe('/books/7/shelf/')
    expect(body(mock.calls[0])).toEqual({
      status: 'WISH',
      rating: null,
      started_at: null,
      finished_at: null,
    })
    expect(shelf.entry.value).toMatchObject({ id: 11, status: 'WISH' })
    expect(shelf.confirmed.value).toBe(shelf.entry.value)
    expect(shelf.saving.value).toBe(false)
  })

  it('실패하면 이전 값으로 되돌리고 onError 를 부른다', async () => {
    mock = mockHttp(() => [500, { code: 'server_error', message: '잠시 후 다시 시도해 주세요.' }])
    const onError = vi.fn()
    const shelf = useShelfEntry(7, ENTRY, { onError })

    const pending = shelf.setStatus('READ')
    expect(shelf.entry.value.status).toBe('READ')
    await pending

    expect(shelf.entry.value).toBe(ENTRY)
    expect(onError).toHaveBeenCalledTimes(1)
    expect(onError.mock.calls[0][0]).toMatchObject({ status: 500, code: 'server_error' })
    expect(shelf.error.value?.status).toBe(500)
  })

  it('보내는 중에 또 바꾸면 끝난 뒤 최신 값만 한 번 더 보낸다(latest wins)', async () => {
    const gates = [deferred(), deferred()]
    mock = mockHttp(async (config) => {
      await gates[mock.calls.length - 1].promise
      return echoServer(config)
    })
    const shelf = useShelfEntry(7, null)

    const first = shelf.setStatus('WISH')
    await tick()
    shelf.setStatus('READING')
    expect(shelf.entry.value.status).toBe('READING')

    gates[0].resolve()
    await tick()
    // 첫 응답(WISH)이 와도 화면은 사용자가 마지막에 고른 값을 유지한다.
    expect(shelf.entry.value.status).toBe('READING')

    gates[1].resolve()
    await first

    expect(mock.calls).toHaveLength(2)
    expect(body(mock.calls[1]).status).toBe('READING')
    expect(shelf.entry.value).toMatchObject({ id: 11, status: 'READING' })
  })

  it('두 번째 저장이 실패하면 첫 번째로 확인된 서버 값으로 되돌린다', async () => {
    const gate = deferred()
    mock = mockHttp(async (config) => {
      if (mock.calls.length === 1) {
        await gate.promise
        return echoServer(config)
      }
      return [400, { code: 'validation_error', message: '날짜를 확인해 주세요.' }]
    })
    const onError = vi.fn()
    const shelf = useShelfEntry(7, null, { onError })

    const pending = shelf.setStatus('WISH')
    await tick()
    shelf.setStatus('READ')
    gate.resolve()
    await pending

    expect(shelf.entry.value).toMatchObject({ id: 11, status: 'WISH' })
    expect(onError).toHaveBeenCalledTimes(1)
  })

  it('바꿨다가 되돌리면 요청하지 않는다', async () => {
    mock = mockHttp(echoServer)
    const shelf = useShelfEntry(7, ENTRY)

    shelf.setRating(3)
    shelf.setRating(null)
    await shelf.flush()

    expect(mock.calls).toHaveLength(0)
    expect(shelf.entry.value).toBe(ENTRY)
  })
})

describe('useShelfEntry — 별점', () => {
  it('연달아 바꾼 별점은 모아서 마지막 값 한 번만 보낸다', async () => {
    vi.useFakeTimers()
    mock = mockHttp(echoServer)
    const shelf = useShelfEntry(7, ENTRY)

    shelf.setRating(2)
    shelf.setRating(3)
    shelf.setRating(5)
    expect(shelf.entry.value.rating).toBe(5)
    expect(mock.calls).toHaveLength(0)

    await vi.advanceTimersByTimeAsync(RATING_SAVE_DELAY)
    await shelf.flush()

    expect(mock.calls).toHaveLength(1)
    expect(body(mock.calls[0])).toMatchObject({ status: 'WISH', rating: 5 })
  })

  it('서재에 없을 때 별점을 남기면 다 읽음(+오늘 날짜)으로 담는다', async () => {
    mock = mockHttp(echoServer)
    const shelf = useShelfEntry(7, null)

    shelf.setRating(4)
    expect(shelf.entry.value).toMatchObject({ status: 'READ', rating: 4 })
    await shelf.flush()

    expect(body(mock.calls[0])).toEqual({
      status: 'READ',
      rating: 4,
      started_at: null,
      finished_at: todayInSeoul(),
    })
  })

  it('컴포넌트가 사라질 때 대기 중인 저장을 바로 보낸다', async () => {
    mock = mockHttp(echoServer)
    const scope = effectScope()
    const shelf = scope.run(() => useShelfEntry(7, ENTRY))

    shelf.setRating(5)
    expect(mock.calls).toHaveLength(0)
    scope.stop()
    await tick()

    expect(mock.calls).toHaveLength(1)
    expect(body(mock.calls[0]).rating).toBe(5)
  })
})

describe('useShelfEntry — 서재에서 빼기', () => {
  it('즉시 사라지고 DELETE 를 보낸다', async () => {
    mock = mockHttp(echoServer)
    const shelf = useShelfEntry(7, ENTRY)

    const pending = shelf.remove()
    expect(shelf.entry.value).toBeNull()
    await pending

    expect(mock.calls[0].method).toBe('delete')
    expect(mock.calls[0].url).toBe('/books/7/shelf/')
    expect(shelf.entry.value).toBeNull()
    expect(shelf.confirmed.value).toBeNull()
  })

  it('실패하면 원래 항목을 되살린다', async () => {
    mock = mockHttp(() => 'network')
    const onError = vi.fn()
    const shelf = useShelfEntry(7, ENTRY, { onError })

    await shelf.remove()

    expect(shelf.entry.value).toBe(ENTRY)
    expect(onError.mock.calls[0][0].code).toBe('network_error')
  })

  it('이미 없는 항목(404)이면 지운 것으로 본다', async () => {
    mock = mockHttp(() => [404, { code: 'not_found', message: '없음' }])
    const onError = vi.fn()
    const shelf = useShelfEntry(7, ENTRY, { onError })

    await shelf.remove()

    expect(shelf.entry.value).toBeNull()
    expect(onError).not.toHaveBeenCalled()
  })
})
