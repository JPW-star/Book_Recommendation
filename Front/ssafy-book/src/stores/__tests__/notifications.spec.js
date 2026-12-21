import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useNotificationStore } from '@/stores/notifications'
import { mockHttp, tick } from '@/test/mockAdapter'

const COUNT_URL = '/notifications/unread-count/'

function deferred() {
  let resolve
  const promise = new Promise((r) => (resolve = r))
  return { promise, resolve }
}

/** unread-count 응답을 하나씩 손으로 풀어 주는 서버. 읽음 처리는 바로 204. */
function gatedServer() {
  const gates = []
  const server = { unread: 0 }
  mock = mockHttp(async (config) => {
    if (config.url === COUNT_URL) {
      const gate = deferred()
      gates.push(gate)
      const count = await gate.promise
      return [200, { count: count ?? server.unread }]
    }
    if (config.url === '/notifications/read-all/') {
      server.unread = 0
      return [204, null]
    }
    if (config.method === 'post') {
      server.unread = Math.max(0, server.unread - 1)
      return [204, null]
    }
    return [404, null]
  })
  return { gates, server }
}

const countCalls = () => mock.calls.filter((c) => c.url === COUNT_URL)

let mock

beforeEach(() => {
  setActivePinia(createPinia())
})

afterEach(() => {
  useNotificationStore().stop()
  mock?.restore()
  vi.useRealTimers()
})

describe('notifications store — 늦게 온 응답', () => {
  it('stop() 뒤에 도착한 폴링 응답은 개수를 되살리지 않는다', async () => {
    const { gates } = gatedServer()
    const store = useNotificationStore()

    store.start()
    await tick()
    expect(gates).toHaveLength(1)
    store.stop()
    gates[0].resolve(7)
    await tick()

    expect(store.unreadCount).toBe(0)
    expect(store.polling).toBe(false)
  })

  it('먼저 시작한 요청이 나중에 끝나도 최신 요청의 값을 덮어쓰지 않는다', async () => {
    const { gates } = gatedServer()
    const store = useNotificationStore()

    const older = store.fetchUnreadCount()
    const newer = store.fetchUnreadCount()
    await tick()
    gates[1].resolve(3)
    await newer
    gates[0].resolve(9)
    await older

    expect(store.unreadCount).toBe(3)
  })

  it('로컬 변경(setUnreadCount) 이전에 시작한 폴링은 무시한다', async () => {
    const { gates } = gatedServer()
    const store = useNotificationStore()

    const poll = store.fetchUnreadCount()
    store.setUnreadCount(1)
    await tick()
    gates[0].resolve(5)
    await poll

    expect(store.unreadCount).toBe(1)
  })
})

describe('notifications store — 읽음 처리', () => {
  it('같은 알림을 두 번 읽음 처리해도 한 번만 줄이고, 끝나면 서버 개수로 맞춘다', async () => {
    const { gates, server } = gatedServer()
    server.unread = 3
    const store = useNotificationStore()
    store.setUnreadCount(3)

    await store.markRead(5, { wasUnread: true })
    expect(store.unreadCount).toBe(2)
    // 다른 곳(축하 모달)에서 같은 알림을 다시 읽음 처리
    await store.markRead(5, { wasUnread: true })
    expect(store.unreadCount).toBe(2)

    // 읽음 처리마다 서버 개수를 다시 불러온다.
    expect(countCalls()).toHaveLength(2)
    gates.forEach((g) => g.resolve())
    await tick()
    expect(store.unreadCount).toBe(server.unread)
  })

  it('이미 읽은 알림(wasUnread=false)이면 줄이지 않는다', async () => {
    gatedServer()
    const store = useNotificationStore()
    store.setUnreadCount(2)

    await store.markRead(1, { wasUnread: false })

    expect(store.unreadCount).toBe(2)
  })

  it('읽음 처리 전에 시작한 폴링이 늦게 와도 줄어든 개수를 되돌리지 않는다', async () => {
    const { gates } = gatedServer()
    const store = useNotificationStore()
    store.setUnreadCount(2)

    const stalePoll = store.fetchUnreadCount()
    await store.markRead(1, { wasUnread: true })
    expect(store.unreadCount).toBe(1)

    gates[0].resolve(2) // 읽음 처리 전 서버 값
    await stalePoll
    expect(store.unreadCount).toBe(1)

    gates[1].resolve(1) // 읽음 처리 후 다시 불러온 값
    await tick()
    expect(store.unreadCount).toBe(1)
  })

  it('모두 읽음은 0 으로 만들고 서버 개수를 다시 불러온다(그 사이 새 알림 반영)', async () => {
    const { gates } = gatedServer()
    const store = useNotificationStore()
    store.setUnreadCount(4)

    await store.markAllRead()
    expect(store.unreadCount).toBe(0)
    expect(countCalls()).toHaveLength(1)

    gates[0].resolve(1)
    await tick()
    expect(store.unreadCount).toBe(1)
  })

  it('읽음 처리 중에 로그아웃(stop)하면 끝나도 개수를 건드리지 않는다', async () => {
    const gate = deferred()
    mock = mockHttp(async (config) => {
      if (config.url === '/notifications/3/read/') {
        await gate.promise
        return [204, null]
      }
      return [200, { count: 0 }]
    })
    const store = useNotificationStore()
    store.setUnreadCount(2)

    const pending = store.markRead(3, { wasUnread: true })
    store.stop()
    gate.resolve()
    await pending

    expect(store.unreadCount).toBe(0)
    expect(countCalls()).toHaveLength(0)
  })

  it('stop() 후에는 같은 id 라도 다시 줄일 수 있다(세션마다 기록을 비운다)', async () => {
    gatedServer()
    const store = useNotificationStore()
    store.setUnreadCount(2)
    await store.markRead(8)
    expect(store.unreadCount).toBe(1)

    store.stop()
    store.setUnreadCount(2)
    await store.markRead(8)

    expect(store.unreadCount).toBe(1)
  })

  it('읽음 처리가 실패하면 reject 하고 개수는 그대로 둔다', async () => {
    mock = mockHttp((config) => (config.method === 'post' ? [500, null] : [200, { count: 9 }]))
    const store = useNotificationStore()
    store.setUnreadCount(2)

    await expect(store.markRead(1)).rejects.toMatchObject({ status: 500 })

    expect(store.unreadCount).toBe(2)
    expect(countCalls()).toHaveLength(0)
  })
})
