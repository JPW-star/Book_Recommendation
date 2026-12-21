import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import { routes } from '@/router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { mockHttp } from '@/test/mockAdapter'
import NotificationsView from '@/views/notifications/NotificationsView.vue'

const Stub = { render: () => null }

/** 숨김 처리 알림은 이동할 곳이 없어 버튼으로 그려진다(클릭해도 화면이 바뀌지 않는다). */
const note = (id, extra = {}) => ({
  id,
  type: 'CONTENT_HIDDEN',
  actor: null,
  thread: { id: 10 + id, title: `기록 ${id}` },
  comment_id: null,
  payload: {},
  message: `알림 ${id}`,
  is_read: false,
  created_at: `2026-12-21T10:0${id}:00+09:00`,
  ...extra,
})

/** 읽음 상태를 기억하는 가짜 서버 */
function notificationServer(initial, { failRead = false } = {}) {
  const items = initial.map((n) => ({ ...n }))
  const unread = () => items.filter((n) => !n.is_read)
  mock = mockHttp((config) => {
    const { url, method } = config
    if (url === '/notifications/unread-count/') return [200, { count: unread().length }]
    if (url === '/notifications/' && method === 'get') {
      // 응답은 JSON 처럼 매번 새 객체로 준다(서버 상태와 화면 상태를 공유하지 않게).
      const results = (config.params?.unread ? unread() : items).map((n) => ({ ...n }))
      return [200, { count: results.length, next: null, previous: null, results }]
    }
    if (url === '/notifications/read-all/') {
      items.forEach((n) => (n.is_read = true))
      return [204, null]
    }
    const match = /^\/notifications\/(\d+)\/read\/$/.exec(url)
    if (match) {
      if (failRead) return [500, null]
      items.find((n) => n.id === Number(match[1])).is_read = true
      return [204, null]
    }
    return [404, null]
  })
}

let mock
let pinia
let wrapper

async function mountAt(path) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: routes.map((r) => ({ ...r, component: Stub })),
  })
  await router.push(path)
  const auth = useAuthStore()
  auth.accessToken = 'token'
  auth.me = { id: 1, username: 'me', rank: 'R1' }
  useNotificationStore().setUnreadCount(2)
  wrapper = mount(NotificationsView, {
    global: { plugins: [pinia, router] },
    attachTo: document.body,
  })
  await flushPromises()
  return router
}

const rows = () => wrapper.findAll('.noti')
const markAllButton = () => wrapper.findAll('button').find((b) => b.text().includes('모두 읽음'))

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
})

afterEach(() => {
  wrapper?.unmount()
  mock?.restore()
  document.body.innerHTML = ''
})

describe('NotificationsView — 전체 필터', () => {
  it('누른 알림은 목록에 남고 읽음으로만 바뀐다', async () => {
    notificationServer([note(2), note(1)])
    await mountAt('/notifications')

    await rows()[0].trigger('click')
    await flushPromises()

    expect(rows()).toHaveLength(2)
    expect(rows()[0].classes()).not.toContain('is-unread')
    expect(useNotificationStore().unreadCount).toBe(1)
  })

  it('모두 읽음은 목록을 그대로 두고 모두 읽음으로 표시한다', async () => {
    notificationServer([note(2), note(1)])
    await mountAt('/notifications')

    await markAllButton().trigger('click')
    await flushPromises()

    expect(rows()).toHaveLength(2)
    expect(wrapper.findAll('.noti.is-unread')).toHaveLength(0)
  })
})

describe('NotificationsView — 안 읽음 필터', () => {
  it('읽음 처리한 알림은 목록에서 빠진다', async () => {
    notificationServer([note(2), note(1)])
    await mountAt('/notifications?filter=unread')
    expect(rows()).toHaveLength(2)

    await rows()[1].trigger('click')
    await flushPromises()

    expect(rows()).toHaveLength(1)
    expect(rows()[0].text()).toContain('알림 2')
    expect(useNotificationStore().unreadCount).toBe(1)
  })

  it('읽음 처리가 실패하면 목록에 안 읽음으로 남는다', async () => {
    notificationServer([note(2), note(1)], { failRead: true })
    await mountAt('/notifications?filter=unread')

    await rows()[1].trigger('click')
    await flushPromises()

    expect(rows()).toHaveLength(2)
    expect(wrapper.findAll('.noti.is-unread')).toHaveLength(2)
  })

  it('모두 읽음이면 목록을 비우고 빈 상태를 보여 준다', async () => {
    notificationServer([note(2), note(1)])
    await mountAt('/notifications?filter=unread')

    await markAllButton().trigger('click')
    await flushPromises()

    expect(rows()).toHaveLength(0)
    expect(wrapper.text()).toContain('읽지 않은 알림이 없어요')
    expect(useNotificationStore().unreadCount).toBe(0)
  })

  it('더 불러올 페이지가 남아 있었으면 모두 읽음 후 서버 목록을 다시 불러온다', async () => {
    const first = [note(3), note(2)]
    let readAll = false
    mock = mockHttp((config) => {
      if (config.url === '/notifications/unread-count/') return [200, { count: readAll ? 0 : 3 }]
      if (config.url === '/notifications/read-all/') {
        readAll = true
        return [204, null]
      }
      if (config.url === '/notifications/') {
        return readAll
          ? [200, { count: 0, next: null, previous: null, results: [] }]
          : [200, { count: 3, next: 'p2', previous: null, results: first }]
      }
      return [404, null]
    })
    await mountAt('/notifications?filter=unread')
    const before = mock.calls.filter((c) => c.url === '/notifications/').length

    await markAllButton().trigger('click')
    await flushPromises()

    const listCalls = mock.calls.filter((c) => c.url === '/notifications/')
    expect(listCalls.length).toBeGreaterThan(before)
    expect(listCalls.at(-1).params).toMatchObject({ unread: true, page: 1 })
    expect(rows()).toHaveLength(0)
    expect(wrapper.text()).toContain('읽지 않은 알림이 없어요')
  })
})
