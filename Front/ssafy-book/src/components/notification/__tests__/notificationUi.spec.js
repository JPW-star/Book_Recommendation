import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import NotificationBell from '@/components/layout/NotificationBell.vue'
import AchievementModal from '@/components/notification/AchievementModal.vue'
import NotificationsView from '@/views/notifications/NotificationsView.vue'
import { routes } from '@/router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
const page = (results) => ({ count: results.length, next: null, previous: null, results })
const note = (id, type, extra = {}) => ({
  id,
  type,
  actor: { id: 2, username: 'sprout', rank: 'R2' },
  thread: { id: 10 + id, title: `기록 ${id}` },
  comment_id: null,
  payload: {},
  message: `알림 ${id}`,
  is_read: false,
  created_at: `2026-12-21T10:0${id}:00+09:00`,
  ...extra,
})

let mock
let pinia
let router
const mounted = []

function setup(unread) {
  pinia = createPinia()
  setActivePinia(pinia)
  router = createRouter({
    history: createMemoryHistory(),
    routes: routes.map((r) => ({ ...r, component: Stub })),
  })
  const auth = useAuthStore()
  auth.setMe({ id: 1, username: 'me', rank: 'R1', reputation: 40 })
  useNotificationStore().setUnreadCount(unread)
}

function mountWith(component) {
  const wrapper = mount(component, {
    global: { plugins: [pinia, router] },
    attachTo: document.body,
  })
  mounted.push(wrapper)
  return wrapper
}

const posted = (url) => mock.calls.some((c) => c.method === 'post' && c.url === url)

beforeEach(async () => {
  setup(0)
  await router.push('/')
})

afterEach(() => {
  mounted.splice(0).forEach((w) => w.unmount())
  mock?.restore()
  document.body.innerHTML = ''
})

describe('NotificationBell', () => {
  it('열면 최근 알림을 불러오고, 알림을 누르면 읽음 처리하고 개수를 줄인 뒤 닫힌다', async () => {
    setup(2)
    await router.push('/')
    const server = { unread: 2 }
    mock = mockHttp((config) => {
      if (config.url === '/notifications/unread-count/') return [200, { count: server.unread }]
      if (config.url === '/notifications/')
        return [200, page([note(2, 'THREAD_LIKE'), note(1, 'FOLLOW')])]
      if (config.url === '/notifications/2/read/') {
        server.unread -= 1
        return [204, null]
      }
      return [404, null]
    })
    const wrapper = mountWith(NotificationBell)
    const button = wrapper.get('button.bell__button')
    expect(button.attributes('aria-label')).toContain('2개')

    await button.trigger('click')
    await flushPromises()

    expect(button.attributes('aria-expanded')).toBe('true')
    expect(mock.calls.find((c) => c.url === '/notifications/').params).toMatchObject({
      page_size: 5,
    })
    const items = wrapper.findAll('.noti')
    expect(items).toHaveLength(2)
    expect(items[0].text()).toContain('알림 2')

    await items[0].trigger('click')
    await flushPromises()

    expect(posted('/notifications/2/read/')).toBe(true)
    expect(useNotificationStore().unreadCount).toBe(1)
    expect(button.attributes('aria-expanded')).toBe('false')
  })

  it('불러오기에 실패하면 다시 시도 버튼을 보여 준다', async () => {
    mock = mockHttp((config) =>
      config.url === '/notifications/' ? [500, null] : [200, { count: 0 }],
    )
    const wrapper = mountWith(NotificationBell)

    await wrapper.get('button.bell__button').trigger('click')
    await flushPromises()

    expect(wrapper.get('[role="alert"]').text()).toContain('다시 시도')
  })
})

describe('AchievementModal', () => {
  const dialog = () => document.body.querySelector('[role="dialog"]')

  it('읽지 않은 배지 획득 알림이 있으면 축하 모달을 띄우고, 확인하면 읽음 처리한다', async () => {
    setup(1)
    await router.push('/')
    mock = mockHttp((config) => {
      if (config.url === '/notifications/')
        return [
          200,
          page([
            note(3, 'BADGE_ACQUIRED', {
              actor: null,
              thread: null,
              payload: { badge: 'THREAD_5' },
            }),
            note(2, 'THREAD_LIKE'),
          ]),
        ]
      if (config.url === '/notifications/3/read/') return [204, null]
      return [404, null]
    })

    mountWith(AchievementModal)
    await flushPromises()

    expect(mock.calls[0].params).toMatchObject({ unread: true })
    expect(dialog()).not.toBeNull()
    expect(dialog().textContent).toContain('소통의 시작')

    document.body.querySelector('.achievement__confirm').click()
    await flushPromises()

    expect(posted('/notifications/3/read/')).toBe(true)
    expect(useNotificationStore().unreadCount).toBe(0)
    expect(dialog()).toBeNull()
  })

  it('읽지 않은 알림이 한 페이지를 넘어도 뒤 페이지의 축하 알림을 찾는다', async () => {
    setup(101)
    await router.push('/')
    const likes = Array.from({ length: 100 }, (_, i) => note(i + 10, 'THREAD_LIKE'))
    mock = mockHttp((config) => {
      if (config.url !== '/notifications/') return [404, null]
      return config.params.page === 1
        ? [200, { count: 101, next: 'p2', previous: null, results: likes }]
        : [200, page([note(4, 'LEVEL_UP', { actor: null, thread: null, payload: { rank: 'R2' } })])]
    })

    mountWith(AchievementModal)
    await flushPromises()

    const listCalls = mock.calls.filter((c) => c.url === '/notifications/')
    expect(listCalls.map((c) => c.params)).toEqual([
      { unread: true, page: 1, page_size: 100 },
      { unread: true, page: 2, page_size: 100 },
    ])
    expect(dialog()).not.toBeNull()
  })

  it('읽지 않은 알림이 없으면 아무것도 요청하지 않는다', async () => {
    mock = mockHttp(() => [404, null])
    mountWith(AchievementModal)
    await flushPromises()

    expect(mock.calls).toHaveLength(0)
    expect(dialog()).toBeNull()
  })
})

describe('NotificationsView', () => {
  it('누르면 읽음 처리하고, 모두 읽음은 목록과 개수를 함께 갱신한다', async () => {
    setup(2)
    await router.push('/notifications')
    const server = { unread: 2 }
    mock = mockHttp((config) => {
      if (config.url === '/notifications/unread-count/') return [200, { count: server.unread }]
      if (config.url === '/notifications/')
        return [200, page([note(2, 'THREAD_COMMENT'), note(1, 'CONTENT_HIDDEN', { actor: null })])]
      if (config.url === '/notifications/read-all/') server.unread = 0
      else if (config.method === 'post') server.unread -= 1
      if (config.method === 'post') return [204, null]
      return [404, null]
    })
    const wrapper = mountWith(NotificationsView)
    await flushPromises()

    const items = wrapper.findAll('.noti')
    expect(items).toHaveLength(2)
    // 숨김 처리 알림은 이동할 곳이 없어 버튼으로 그린다.
    expect(items[1].element.tagName).toBe('BUTTON')

    await items[1].trigger('click')
    await flushPromises()
    expect(posted('/notifications/1/read/')).toBe(true)
    expect(useNotificationStore().unreadCount).toBe(1)
    expect(wrapper.findAll('.noti.is-unread')).toHaveLength(1)

    const markAll = wrapper.findAll('button').find((b) => b.text().includes('모두 읽음'))
    await markAll.trigger('click')
    await flushPromises()
    expect(posted('/notifications/read-all/')).toBe(true)
    expect(useNotificationStore().unreadCount).toBe(0)
    expect(wrapper.findAll('.noti.is-unread')).toHaveLength(0)
  })

  it('안 읽음 필터는 ?filter=unread 와 동기화되고 unread=true 로 요청한다', async () => {
    mock = mockHttp((config) =>
      config.url === '/notifications/' ? [200, page([])] : [200, { count: 0 }],
    )
    await router.push('/notifications?filter=unread')
    const wrapper = mountWith(NotificationsView)
    await flushPromises()

    const listCall = mock.calls.find((c) => c.url === '/notifications/')
    expect(listCall.params).toMatchObject({ unread: true, page: 1 })
    expect(wrapper.text()).toContain('읽지 않은 알림이 없어요')
  })
})
