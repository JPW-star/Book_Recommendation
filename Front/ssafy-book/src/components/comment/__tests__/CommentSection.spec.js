import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'

import CommentSection from '@/components/comment/CommentSection.vue'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { mockHttp } from '@/test/mockAdapter'

const Stub = { render: () => null }
const comment = (id, extra = {}) => ({
  id,
  thread: 7,
  user: { id: 1, username: 'garden', rank: 'R2' },
  content: `댓글 ${id}`,
  is_owner: true,
  created_at: '2026-12-20T10:00:00+09:00',
  updated_at: '2026-12-20T10:00:00+09:00',
  ...extra,
})

let mock
let pinia
let wrapper

async function mountSection() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: Stub },
      { path: '/users/:username', name: 'profile', component: Stub },
      { path: '/signin', name: 'signin', component: Stub },
    ],
  })
  await router.push('/')
  wrapper = mount(CommentSection, {
    props: { threadId: 7 },
    global: { plugins: [pinia, router] },
  })
  await flushPromises()
  return wrapper
}

/** 서버 흉내: 댓글 ids 를 pageSize(20)씩, 지우면 서버에서도 빠진다. */
function server(ids, extra = () => ({})) {
  const store = [...ids]
  mock = mockHttp((config) => {
    if (config.method === 'delete') {
      const id = Number(config.url.match(/\/comments\/(\d+)\//)[1])
      store.splice(store.indexOf(id), 1)
      return [204, null]
    }
    if (config.url.includes('/unhide/')) {
      const id = Number(config.url.match(/comment\/(\d+)\//)[1])
      return [200, { target_type: 'comment', id, is_hidden: false }]
    }
    const pageNo = config.params?.page ?? 1
    const size = config.params?.page_size ?? 20
    const start = (pageNo - 1) * size
    return [
      200,
      {
        count: store.length,
        next: start + size < store.length ? 'n' : null,
        previous: null,
        results: store.slice(start, start + size).map((id) => comment(id, extra(id))),
      },
    ]
  })
}

beforeEach(() => {
  pinia = createPinia()
  setActivePinia(pinia)
  const auth = useAuthStore()
  auth.accessToken = 'tok'
  auth.me = { id: 1, username: 'garden', is_staff: true }
})

afterEach(() => {
  wrapper?.unmount()
  mock?.restore()
})

async function deleteComment(id) {
  const item = wrapper.findAll('.comments__item').find((li) => li.text().includes(`댓글 ${id}`))
  const button = item.findAll('button').find((b) => b.text() === '삭제')
  await button.trigger('click')
  await flushPromises()
  useUiStore().resolveConfirm(true)
  await flushPromises()
}

describe('CommentSection', () => {
  it('불러온 댓글을 모두 지워도 다음 페이지가 있으면 빈 안내 대신 이어서 불러온다', async () => {
    const ids = Array.from({ length: 21 }, (_, i) => i + 1)
    server(ids.slice(0, 21))
    await mountSection()
    expect(wrapper.findAll('.comments__item')).toHaveLength(20)

    // 첫 페이지만 있는 상태에서 20개를 모두 지운다.
    for (const id of ids.slice(0, 20)) await deleteComment(id)

    expect(wrapper.text()).not.toContain('아직 댓글이 없어요')
    const items = wrapper.findAll('.comments__item')
    expect(items).toHaveLength(1)
    expect(items[0].text()).toContain('댓글 21')
  })

  it('다음 페이지가 없을 때만 빈 안내를 보여 준다', async () => {
    server([1])
    await mountSection()
    await deleteComment(1)
    expect(wrapper.text()).toContain('아직 댓글이 없어요')
  })

  it('staff 는 숨김 댓글의 숨김을 해제할 수 있다', async () => {
    server([1, 2], (id) => ({ is_hidden: id === 2 }))
    await mountSection()
    expect(wrapper.text()).toContain('숨김')

    const button = wrapper.findAll('button').find((b) => b.text() === '숨김 해제')
    const unhideCalled = () => mock.calls.some((c) => c.url === '/moderation/comment/2/unhide/')

    // 확인창에서 취소하면 요청하지 않는다
    await button.trigger('click')
    await flushPromises()
    expect(useUiStore().confirmState).toMatchObject({ confirmText: '숨김 해제' })
    useUiStore().resolveConfirm(false)
    await flushPromises()
    expect(unhideCalled()).toBe(false)

    // 확인하면 해제한다
    await button.trigger('click')
    await flushPromises()
    useUiStore().resolveConfirm(true)
    await flushPromises()

    expect(unhideCalled()).toBe(true)
    expect(wrapper.findAll('button').some((b) => b.text() === '숨김 해제')).toBe(false)
  })
})
